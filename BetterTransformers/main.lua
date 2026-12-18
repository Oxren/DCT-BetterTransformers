-- Custom buildables are declared in buildables/*.json.
-- Their outside: true setting permits placement outside normal build zones.

local BUILDABLE_ID = "NOX400_Transformer"
local NOX800_ID = "NOX800_Transformer"
local FAN_FRAMES = 12
local FAN_GROUPS = { "fan_lower", "fan_upper" }

local function object_key(actor)
  local ok, address = pcall(function() return actor:GetAddress() end)
  return ok and tostring(address) or tostring(actor)
end

local function same_object(a, b)
  if a == b then return true end
  if not DCT.valid(a) or not DCT.valid(b) then return false end
  local ok, aa, bb = pcall(function() return a:GetAddress(), b:GetAddress() end)
  return ok and aa ~= nil and aa == bb
end

local function has_cable(route)
  if not DCT.valid(route) then return false end
  local ok, count = pcall(function() return route.Plugs:GetArrayNum() end)
  return ok and type(count) == "number" and count > 0
end

local function input_connected(transformer)
  local ok, route = pcall(function() return transformer.InputRoute end)
  return ok and has_cable(route)
end

-- The input route is owned by the transformer. Output cables are represented by their connected
-- distributor or rack's source/route fields, so require at least one such route back to this unit.
local OUTPUT_LINKS = {
  { class = "DCTDistributor", source = "InputSource", route = "InputRoute" },
  { class = "DCTDistributor12", source = "InputSource", route = "InputRoute" },
  { class = "DCTServerRack", source = "PowerSource", route = "PowerRoute" },
}

local function output_connected(transformer)
  for _, link in ipairs(OUTPUT_LINKS) do
    local ok, devices = pcall(DCT.find_all, link.class)
    if ok and type(devices) == "table" then
      for _, device in ipairs(devices) do
        if DCT.valid(device) then
          local read_ok, source, route = pcall(function() return device[link.source], device[link.route] end)
          if read_ok and same_object(source, transformer) and has_cable(route) then return true end
        end
      end
    end
  end
  return false
end

local function show_frame(look, frame, visible)
  for _, fan in ipairs(FAN_GROUPS) do
    pcall(function() look:show(fan .. "_frame_" .. frame, visible) end)
  end
end

local fan_states = {}
local function animate_fans()
  local alive = {}
  for _, transformer in ipairs(DCT.placed(NOX800_ID) or {}) do
    if DCT.valid(transformer) then
      local key = object_key(transformer)
      alive[key] = true
      local look = DCT.mesh.look_of(transformer)
      if look then
        local state = fan_states[key]
        if not state then
          -- Start with one stationary frame; the other OBJ fan frames default visible.
          for frame = 0, FAN_FRAMES - 1 do show_frame(look, frame, false) end
          show_frame(look, 0, true)
          state = { actor = transformer, frame = 0, connected = false, connection_check = 0 }
          fan_states[key] = state
        end

        -- Cable topology changes infrequently; poll it every half-second, not every animation tick.
        if state.connection_check <= 0 then
          state.connected = input_connected(transformer) and output_connected(transformer)
          state.connection_check = 4
        else
          state.connection_check = state.connection_check - 1
        end
        local next_frame = state.connected and ((state.frame + 1) % FAN_FRAMES) or 0
        if next_frame ~= state.frame then
          show_frame(look, state.frame, false)
          show_frame(look, next_frame, true)
          state.frame = next_frame
        end
      end
    end
  end
  for key, state in pairs(fan_states) do
    if not alive[key] or not DCT.valid(state.actor) then fan_states[key] = nil end
  end
end

DCT.every(100, animate_fans)

DCT.on("mods_loaded", function()
  DCT.log("loaded custom buildables %s (400 kW) and %s (800 kW)", BUILDABLE_ID, NOX800_ID)
end)
