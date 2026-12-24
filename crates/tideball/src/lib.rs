//! Tideball. Steal a shot, bank it off a wall or lift it over a defender.
//! The authority alone moves the score and kicks the three physics balls.
use sdk::prelude::*;

const CORAL: Colour = Colour(0xff563e);
const BLUE: Colour = Colour(0x23aeff);
const GOLD: Colour = Colour(0xffbd20);
const PLAY: u64 = 90 * 60;
const BREAK: u64 = 6 * 60;

#[table(replicated, important)]
pub struct Striker {
    #[field(player)]
    pub player: u32,
    #[field(position)]
    pub pos: Vec3,
    #[field(rotation)]
    pub yaw: f32,
    #[field(look, default=Asset::FIGURE)]
    pub avatar: Asset,
    #[field(colour)]
    pub coat: Colour,
    #[field(body, default=Body::CHARACTER)]
    pub body: Body,
    #[field(walk)]
    pub walk: Vec3,
    #[field(velocity)]
    pub velocity: Vec3,
    #[field(ground)]
    pub ground: bool,
    #[field(jump)]
    pub warp: u32,
    pub cooldown: u32,
    pub dash: u32,
    pub wish: u32,
    pub points: u32,
    pub spawn: Vec3,
}
#[table(replicated, owner, important)]
pub struct Camera {
    #[field(player)]
    pub player: u32,
    #[field(follow)]
    pub target: Id<Striker>,
    #[field(eye, default=vec3(0.,2.55,0.))]
    pub eye: Vec3,
    #[field(distance, default = 6.0)]
    pub distance: f32,
}
#[table(replicated, important)]
pub struct Ball {
    #[field(position)]
    pub pos: Vec3,
    #[field(rotation)]
    pub rot: Quat,
    #[field(scale, default=Vec3::splat(1.38))]
    pub size: Vec3,
    #[field(colour)]
    pub colour: Colour,
    #[field(look,default=Asset::BALL)]
    pub look: Asset,
    #[field(body,default=Body::FREE)]
    pub body: Body,
    #[field(bounce, default = 0.67)]
    pub bounce: f32,
    #[field(mass, default = 5.0)]
    pub mass: f32,
    #[field(velocity)]
    pub velocity: Vec3,
    #[field(spin)]
    pub spin: Vec3,
    #[field(jump)]
    pub warp: u32,
    pub kicker: u32,
}
#[table(replicated, owner)]
pub struct Label {
    #[field(player)]
    pub player: u32,
    #[field(words)]
    pub text: Text<64>,
    #[field(screen)]
    pub anchor: Vec2,
    #[field(size)]
    pub size: f32,
    #[field(colour)]
    pub colour: Colour,
    pub line: u8,
}

#[table]
pub struct Match {
    pub start: u64,
    pub finish: u64,
    pub coral: u32,
    pub blue: u32,
    pub flash: u64,
    pub last: Colour,
}

#[game(ticks = 60)]
pub struct Tideball {
    players: Table<Striker>,
    cameras: Table<Camera>,
    balls: Table<Ball>,
    hud: Table<Label>,
    rounds: Table<Match>,
}

fn spawn(coral: bool, slot: usize) -> Vec3 {
    let x = [0., -3., 3., -6., 6., -9., 9., 0.][slot % 8];
    let z = 9.0 + (slot / 7 % 4) as f32 * 2.;
    vec3(x, 0.15, if coral { z } else { -z })
}

fn serve(i: usize) -> Vec3 {
    vec3((i as f32 - 1.) * 7., 1.8, 0.)
}

// A stationary player cannot repeatedly score by holding kick at the centre.
// The two flanks serve from different depths to leave space for the gold ball.
fn return_lane(i: usize, turn: u32) -> Vec3 {
    let side = if turn.is_multiple_of(2) { -1. } else { 1. };
    match i {
        0 => vec3(-8., 2.4, 5. * side),
        1 => vec3(5. * side, 2.4, 0.),
        _ => vec3(8., 2.4, -5. * side),
    }
}

fn goal(p: Vec3) -> Option<Colour> {
    (p.z.abs() >= 18.5 && p.x.abs() <= 5.7 && (0.0..=4.5).contains(&p.y)).then_some(if p.z < 0. { CORAL } else { BLUE })
}

fn shot(at: Vec3, ball: Vec3, aim: Vec3, lob: bool) -> Option<Vec3> {
    let delta = ball - at - Vec3::Y;
    if delta.length_squared() > 3.6 * 3.6 || delta.dot(aim) < -0.75 {
        return None;
    }
    Some(aim * if lob { 17. } else { 28. } + Vec3::Y * if lob { 10. } else { 3. })
}

impl Game for Tideball {
    fn start(&mut self, _: &mut World) {
        self.rounds.insert(Match::default());
        for i in 0..3 {
            self.balls.insert(Ball {
                pos: serve(i),
                colour: if i == 1 { GOLD } else { Colour::WHITE },
                ..Ball::default()
            });
        }
    }

    fn tick(&mut self, world: &mut World) {
        self.players.retain(|p| world.player(p.player).is_some());
        self.cameras.retain(|p| world.player(p.player).is_some());
        self.hud.retain(|p| world.player(p.player).is_some());
        if world.players().is_empty() {
            self.rounds.columns_mut().start[0] = 0;
            return;
        }
        for input in world.players() {
            let player = input.player;
            if self.players.columns().player.contains(&player) {
                continue;
            }
            let red = self.players.columns().coat.iter().filter(|c| **c == CORAL).count();
            let blue = self.players.len() - red;
            let coat = if red <= blue { CORAL } else { BLUE };
            let pos = (0..32)
                .map(|i| spawn(coat == CORAL, i))
                .find(|at| self.players.columns().spawn.iter().all(|other| other != at))
                .unwrap_or_else(|| spawn(coat == CORAL, 0));
            let target = self.players.insert(Striker { player, coat, pos, spawn: pos, ..Striker::default() });
            self.cameras.insert(Camera { player, target, ..Camera::default() });
            for line in 0..5 {
                self.hud.insert(Label { player, line, ..Label::default() });
            }
        }
        let now = world.tick();
        let r = self.rounds.columns_mut();
        let restart = r.start[0] == 0 || (r.finish[0] != 0 && now >= r.finish[0] + BREAK);
        if restart {
            r.start[0] = now.max(1);
            r.finish[0] = 0;
            r.coral[0] = 0;
            r.blue[0] = 0;
            r.flash[0] = 0;
            let p = self.players.columns_mut();
            for i in 0..p.player.len() {
                p.pos[i] = p.spawn[i];
                p.velocity[i] = Vec3::ZERO;
                p.warp[i] = p.warp[i].wrapping_add(1);
                p.points[i] = 0;
                p.dash[i] = 0;
                p.cooldown[i] = 0;
            }
        }
        self.predict(world);
        let r = self.rounds.columns_mut();
        let p = self.players.columns_mut();
        let b = self.balls.columns_mut();
        for i in 0..b.pos.len() {
            let net = goal(b.pos[i]);
            if !restart
                && r.finish[0] == 0
                && let Some(side) = net
            {
                let value = if b.colour[i] == GOLD { 2 } else { 1 };
                if side == CORAL {
                    r.coral[0] += value;
                } else {
                    r.blue[0] += value;
                }
                if let Some(k) = p.player.iter().position(|id| *id == b.kicker[i])
                    && p.coat[k] == side
                {
                    p.points[k] += value;
                }
                r.last[0] = side;
                r.flash[0] = now + 90;
                world.show_effect(effects::GLITTER, b.pos[i], 2.);
                log!("Goal at tick {now}, Coral {} Blue {}", r.coral[0], r.blue[0]);
            }
            if restart || net.is_some() || b.pos[i].y < -2. || b.pos[i].x.abs() > 15. || b.pos[i].z.abs() > 21. {
                b.pos[i] = if restart { serve(i) } else { return_lane(i, b.warp[i]) };
                b.velocity[i] = Vec3::ZERO;
                b.spin[i] = Vec3::ZERO;
                b.warp[i] = b.warp[i].wrapping_add(1);
                b.kicker[i] = 0;
            }
        }
        if r.finish[0] == 0 {
            for i in 0..p.player.len() {
                let Some(input) = world.player(p.player[i]) else { continue };
                let lob = input.holds(Button::SECOND);
                if p.cooldown[i] != 0 || !(lob || input.holds(Button::FIRST) || input.holds(Button::USE)) {
                    continue;
                }
                let aim = direction_at(input.angle());
                for j in 0..b.pos.len() {
                    if let Some(v) = shot(p.pos[i], b.pos[j], aim, lob) {
                        b.velocity[j] = v;
                        b.kicker[j] = input.player;
                        p.cooldown[i] = 24;
                        world.show_effect(effects::DUST, b.pos[j], 1.2);
                    }
                }
            }
            if now >= r.start[0] + PLAY || r.coral[0].max(r.blue[0]) >= 7 {
                r.finish[0] = now;
                log!("Final Coral {} Blue {}", r.coral[0], r.blue[0]);
            }
        }
        self.scoreboard(now);
    }

    fn predict(&mut self, world: &mut World) {
        let p = self.players.columns_mut();
        for i in 0..p.player.len() {
            let Some(input) = world.player(p.player[i]) else { continue };
            p.yaw[i] = input.angle();
            p.cooldown[i] = p.cooldown[i].saturating_sub(1);
            p.dash[i] = p.dash[i].saturating_sub(1);
            if input.presses(Button::RUN) && p.dash[i] == 0 {
                p.dash[i] = 96;
                world.show_effect(effects::DUST, p.pos[i], 0.7);
            }
            p.walk[i] = input.walk() * if p.dash[i] > 80 { 15. } else { 7.5 };
            p.wish[i] = if input.presses(Button::JUMP) { 6 } else { p.wish[i].saturating_sub(1) };
            if p.wish[i] > 0 && p.ground[i] {
                p.velocity[i].y = 6.;
                p.wish[i] = 0;
            }
            if p.pos[i].y < -3. || p.pos[i].z.abs() > 21. || p.pos[i].x.abs() > 15. {
                p.pos[i] = p.spawn[i];
                p.velocity[i] = Vec3::ZERO;
                p.warp[i] = p.warp[i].wrapping_add(1);
            }
        }
    }
}

impl Tideball {
    fn scoreboard(&mut self, now: u64) {
        let r = self.rounds.columns();
        let p = self.players.columns();
        let l = self.hud.columns_mut();
        let end = r.finish[0];
        let time = (r.start[0] + PLAY).saturating_sub(now).div_ceil(60);
        let (red, blue) = (r.coral[0], r.blue[0]);
        for i in 0..l.player.len() {
            let Some(k) = p.player.iter().position(|id| *id == l.player[i]) else { continue };
            let coat = p.coat[k];
            let line = l.line[i];
            // The common case only copies static text. Reformat counters when they change.
            let ready = p.dash[k] == 0;
            let refresh =
                l.text[i].as_str().is_empty() || now % 60 == r.start[0] % 60 || r.flash[0] == now + 90 || now == end;
            let (text, x, y, size, c): (Text<64>, _, _, _, _) = match line {
                0 if !refresh => continue,
                0 => (
                    format!("CORAL   {red}     |     {time:02}s     |     {blue}   BLUE").as_str().into(),
                    0.5,
                    0.045,
                    0.052,
                    Colour::WHITE,
                ),
                1 => (
                    if coat == CORAL { "CORAL  /  Attack blue" } else { "BLUE  /  Attack coral" }.into(),
                    0.03,
                    0.915,
                    0.04,
                    coat,
                ),
                2 => (
                    if ready { "SHIFT   Dash ready" } else { "Dash charging" }.into(),
                    0.97,
                    0.915,
                    0.033,
                    Colour::WHITE,
                ),
                3 => (
                    "E or click to kick   /   Right click to lob   /   Gold scores 2".into(),
                    0.5,
                    0.975,
                    0.027,
                    Colour::WHITE,
                ),
                _ if end != 0 => {
                    if now % 60 != end % 60 && !l.text[i].as_str().is_empty() {
                        continue;
                    }
                    let result = if p.player.len() == 1 && red.max(blue) < 7 {
                        "TIME UP"
                    } else if red == blue {
                        "DRAW"
                    } else if red > blue {
                        "CORAL WINS"
                    } else {
                        "BLUE WINS"
                    };
                    (
                        format!(
                            "{result}   /   {} points   /   Next in {}",
                            p.points[k],
                            (end + BREAK - now).div_ceil(60)
                        )
                        .as_str()
                        .into(),
                        0.5,
                        0.32,
                        0.061,
                        GOLD,
                    )
                }
                _ if now < r.flash[0] => (
                    if r.last[0] == CORAL { "CORAL SCORES!" } else { "BLUE SCORES!" }.into(),
                    0.5,
                    0.21,
                    0.056,
                    r.last[0],
                ),
                _ if now < r.start[0] + 300 => ("TIDEBALL    /    First to 7".into(), 0.5, 0.135, 0.035, GOLD),
                _ => (Text::EMPTY, 0.5, 0.14, 0.04, Colour::WHITE),
            };
            l.text[i] = text;
            l.anchor[i] = vec2(x, y);
            l.size[i] = size;
            l.colour[i] = c;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn a_scorer_has_to_move_for_the_next_shot() {
        for i in 0..3 {
            for n in 0..2 {
                let at = return_lane(i, n);
                assert!(at.distance(serve(i)) > 3.6);
                assert!(at.distance(return_lane(i, n + 1)) > 3.6);
                assert_eq!(goal(at), None);
            }
        }
    }
    #[test]
    fn both_nets_have_a_crossbar_and_posts() {
        assert_eq!(goal(vec3(0., 1., -19.)), Some(CORAL));
        assert_eq!(goal(vec3(0., 1., 19.)), Some(BLUE));
        for p in [vec3(6., 1., 19.), vec3(0., 5., 19.), serve(1)] {
            assert_eq!(goal(p), None);
        }
    }
    #[test]
    fn a_kick_needs_reach_and_aim() {
        let kick = |pos, lob| shot(Vec3::ZERO, pos, Vec3::NEG_Z, lob);
        assert!(kick(Vec3::Z, false).is_none());
        assert!(kick(Vec3::NEG_Z * 6., false).is_none());
        let target = vec3(0., 1., -2.);
        assert!(kick(target, true).is_some_and(|v| v.y > 9.));
        assert!(kick(target, false).is_some_and(|v| v.z < -25.));
    }
}
