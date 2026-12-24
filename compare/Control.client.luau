-- LocalScript in StarterPlayerScripts, empty private test place, local client.
-- Keep camera, part flags and positions consistent with make.py and Regatta.
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local Stats = game:GetService("Stats")
local camera = workspace.CurrentCamera
local started = os.clock()
local folder = Instance.new("Folder")
folder.Name = "Regatta"
folder.Parent = workspace

local function block(size, rgb, position)
    local p = Instance.new("Part")
    p.Anchored = true
    p.CanCollide = false
    p.CanQuery = false
    p.CanTouch = false
    p.Material = Enum.Material.SmoothPlastic
    p.Color = rgb
    p.Size = size
    p.Position = position
    p.Parent = folder
    return p
end

local function position(i, tick)
    local n = (tick + i * 15) % 480
    return Vector3.new((i - 7.5) * 6, 1.5, math.abs(n - 240) * 0.4 - 48)
end

local tiles = Color3.fromRGB(39,143,170)
local size = Vector3.new(0.92,0.5,0.92)
for z = 0,249 do
    for x = 0,399 do
        block(size,tiles,Vector3.new(x - 199.5,0,z - 124.5))
    end
    if z % 10 == 9 then RunService.Heartbeat:Wait() end
end
local movers = {}
for i = 0,15 do
    movers[i+1] = block(Vector3.new(2,2,2),Color3.fromRGB(255,113,67),position(i,60))
end
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = math.deg(1)
camera.CFrame = CFrame.lookAt(Vector3.new(0,44,124),Vector3.new(0,0,-12))
camera.Focus = CFrame.new(0,0,-12)
local loaded = os.clock() - started
local intervals = table.create(1800)
local frame = 0
local connection
connection = RunService.PreRender:Connect(function(dt)
    frame += 1
    if frame > 241 then table.insert(intervals,dt*1000) end
    if frame == 2041 then
        connection:Disconnect()
        local summary = {build_s=loaded, viewport=tostring(camera.ViewportSize),
            memory_mb=Stats:GetTotalMemoryUsageMb(), count=#intervals}
        print("Regatta",HttpService:JSONEncode(summary))
        for start = 1,#intervals,50 do
            print("Intervals",start,HttpService:JSONEncode({table.unpack(intervals,start,start+49)}))
        end
        return
    end
    for i,p in movers do p.Position = position(i-1,60+frame) end
end)
