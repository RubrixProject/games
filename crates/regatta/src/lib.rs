//! Fixed-camera comparison workload, independent of Tideball and networking.
use sdk::prelude::*;

#[table(replicated)]
pub struct Marker {
    #[field(position)]
    pub pos: Vec3,
    #[field(look, default=Asset::BLOCK)]
    pub look: Asset,
    #[field(scale, default=vec3(2.,2.,2.))]
    pub size: Vec3,
    #[field(colour, default=Colour(0xff7143))]
    pub colour: Colour,
}
#[game(ticks = 60)]
pub struct Regatta {
    markers: Table<Marker>,
}

fn position(i: usize, tick: u64) -> Vec3 {
    let n = ((tick + i as u64 * 15) % 480) as f32;
    vec3((i as f32 - 7.5) * 6., 1.5, (n - 240.).abs() * 0.4 - 48.)
}
impl Game for Regatta {
    fn start(&mut self, _: &mut World) {
        for i in 0..16 {
            self.markers.insert(Marker { pos: position(i, 0), ..Marker::default() });
        }
    }
    fn tick(&mut self, world: &mut World) {
        for (i, p) in self.markers.columns_mut().pos.iter_mut().enumerate() {
            *p = position(i, world.tick());
        }
    }
}

#[test]
fn the_route_repeats() {
    assert_eq!(position(0, 0), vec3(-45., 1.5, 48.));
    assert_eq!(position(0, 240).z, -48.);
    for i in 0..16 {
        assert_eq!(position(i, 0), position(i, 480));
    }
}
