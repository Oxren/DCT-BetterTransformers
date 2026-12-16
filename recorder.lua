-- Shift+J records selling/removal calls and relevant runtime values for the aimed item.
-- Use a cheap disposable item: the recorder does not sell anything itself.
local M = {}

local MAX_LINES = 700
local FUNCTION_WORDS = {
  "sell", "remove", "refund", "demol", "delete", "destroy", "money", "cost", "pay", "buy",
  "purchase", "place", "order", "build",
}
local VALUE_WORDS = {
  "power", "watt", "capacity", "load", "output", "current", "voltage", "usage", "energy",
  "consum", "input", "max", "transform",
}

local function name_of(x) return x:GetFName():ToString() end

local function valid(o)
  if o == nil then return false end
  local ok, result = pcall(function() return o:IsValid() end)
  return ok and result == true
end

local function unwrap(value)
  local ok, inner = pcall(function() return value:get() end)
  return (ok and inner) or value
end

local function describe(value, prop, depth)
  local ok, out = pcall(function()
    local kind = name_of(prop:GetClass())
    if kind == "StructProperty" and depth < 4 then
      local parts = {}
      prop:GetStruct():ForEachProperty(function(child)
        local n = name_of(child)
        parts[#parts + 1] = n .. "=" .. describe(value[n], child, depth + 1)
      end)
      return "{" .. table.concat(parts, ", ") .. "}"
    end
    if kind == "ObjectProperty" then return valid(value) and value:GetFullName() or "nil" end
    if kind == "NameProperty" or kind == "StrProperty" or kind == "TextProperty" then
      return value:ToString()
    end
    return tostring(value)
  end)
  return ok and out or "?"
end

local function matches(text, words)
  text = text:lower()
  for _, word in ipairs(words) do
    if text:find(word, 1, true) then return true end
  end
  return false
end

local function hit_actor(hit)
  local actor
  pcall(function() actor = hit.HitObjectHandle.ReferenceObject:Get() end)
  if valid(actor) and actor:IsA("/Script/Engine.ActorComponent") then actor = actor:GetOwner() end
  return valid(actor) and actor or nil
end

local function trace(channel, reach)
  local pc = DCT.player()
  if not valid(pc) or not valid(pc.Pawn) then return nil end
  local ksl = DCT.object("/Script/Engine.Default__KismetSystemLibrary")
  local kml = DCT.object("/Script/Engine.Default__KismetMathLibrary")
  local camera = pc.PlayerCameraManager
  if not valid(camera) then return nil end
  local from = camera:GetCameraLocation()
  local direction = kml:GetForwardVector(camera:GetCameraRotation())
  local to = {
    X = from.X + direction.X * reach,
    Y = from.Y + direction.Y * reach,
    Z = from.Z + direction.Z * reach,
  }
  local hit, none = {}, { R = 0, G = 0, B = 0, A = 0 }
  if not ksl:LineTraceSingle(pc.Pawn, from, to, channel, false, { pc.Pawn }, 0, hit, true, none, none, 0) then
    return nil
  end
  return hit_actor(hit)
end

function M.start(api)
  api = api or {}
  local path = DCT.mod.dir .. "/sell_report.txt"
  local lines, recording = 0, false
  local hooked = {}

  local function write(text)
    if lines >= MAX_LINES then return end
    lines = lines + 1
    if lines == MAX_LINES then text = "(report full)" end
    local file = io.open(path, "a")
    if file then file:write(os.date("%H:%M:%S "), text, "\n") file:close() end
  end

  local function signature(fn)
    local params = {}
    fn:ForEachProperty(function(prop)
      params[#params + 1] = name_of(prop:GetClass()) .. " " .. name_of(prop)
    end)
    return "(" .. table.concat(params, ", ") .. ")"
  end

  local function hook_requests(fn)
    local full = fn:GetFullName():match("^%S+%s+(.+)$")
    if not full or hooked[full] then return end
    hooked[full] = true
    local params = {}
    fn:ForEachProperty(function(prop) params[#params + 1] = prop end)
    DCT.hook(full, function(_, ...)
      if not recording then return end
      local args, values = { ... }, {}
      for i, arg in ipairs(args) do
        values[i] = params[i] and (name_of(params[i]) .. "=" .. describe(arg:get(), params[i], 0)) or "?"
      end
      write("CALL " .. full .. "  " .. table.concat(values, "; "))
    end)
  end

  local function list_class(cls, all)
    local stop = { Actor = true, ActorComponent = true, Object = true }
    while valid(cls) and not stop[name_of(cls)] do
      write("CLASS " .. cls:GetFullName())
      cls:ForEachFunction(function(fn)
        local fname = name_of(fn)
        if all or matches(fname, FUNCTION_WORDS) or fname:find("^Server") then
          write("FUNCTION " .. fname .. signature(fn))
        end
        if fname:find("^Server") then hook_requests(fn) end
      end)
      cls = cls:GetSuperStruct()
    end
  end

  local function report_values(obj, label)
    if not valid(obj) then return end
    local seen = {}
    local cls = obj:GetClass()
    while valid(cls) and name_of(cls) ~= "Object" do
      cls:ForEachProperty(function(prop)
        local prop_name = name_of(prop)
        if not seen[prop_name] and matches(prop_name, VALUE_WORDS) then
          seen[prop_name] = true
          local ok, value = pcall(function() return obj[prop_name] end)
          if ok then
            write("VALUE " .. label .. "." .. prop_name .. " (" .. name_of(prop:GetClass()) .. ") = " .. describe(value, prop, 0))
          else
            write("VALUE " .. label .. "." .. prop_name .. " = <could not read>")
          end
        end
      end)
      cls = cls:GetSuperStruct()
    end
  end

  local function report_item(actor)
    write("ITEM " .. actor:GetFullName())
    write("  placed item: " .. tostring(api.is_placed_item(actor)))
    local owner = api.owner_of(actor)
    write("  registered owner: " .. (owner and owner:GetFullName() or "none"))
    write("  selected: " .. tostring(api.selected()[actor:GetFullName()] ~= nil))
    local current = actor
    for depth = 1, 4 do
      local parent = current:GetAttachParentActor()
      if not valid(parent) then parent = current:GetOwner() end
      if not valid(parent) then break end
      write("  parent " .. depth .. ": " .. parent:GetFullName())
      current = parent
    end
    pcall(function() write("  display name: " .. actor.Definition.DisplayName:ToString()) end)
    report_values(actor, "actor")

    -- Power/current-load values may live on one of the actor's components.
    local ok, components = pcall(function()
      return actor:K2_GetComponentsByClass(DCT.object("/Script/Engine.ActorComponent"))
    end)
    if ok and components then
      for i = 1, #components do
        local component = unwrap(components[i])
        if valid(component) then
          local full = component:GetFullName()
          write("COMPONENT " .. full)
          local component_name = component:GetFName():ToString()
          if component_name == "Screen" or component_name == "StatusText" or component_name == "StatusLed" then
            local loc_ok, loc = pcall(function() return component:GetRelativeLocation() end)
            if loc_ok and loc then write(string.format("  RELATIVE_LOCATION %s X=%.3f Y=%.3f Z=%.3f", component_name, loc.X, loc.Y, loc.Z)) end
            local rot_ok, rot = pcall(function() return component:GetRelativeRotation() end)
            if rot_ok and rot then write(string.format("  RELATIVE_ROTATION %s Pitch=%.3f Yaw=%.3f Roll=%.3f", component_name, rot.Pitch, rot.Yaw, rot.Roll)) end
            local scale_ok, scale = pcall(function() return component:GetRelativeScale3D() end)
            if scale_ok and scale then write(string.format("  RELATIVE_SCALE %s X=%.3f Y=%.3f Z=%.3f", component_name, scale.X, scale.Y, scale.Z)) end
            local visible_ok, visible = pcall(function() return component:IsVisible() end)
            if visible_ok then write("  VISIBLE " .. component_name .. " = " .. tostring(visible)) end
            if component_name == "Screen" then
              local widget_ok, widget = pcall(function() return component:GetWidget() end)
              if widget_ok and valid(widget) then write("  SCREEN_WIDGET " .. widget:GetClass():GetFullName()) end
            end
          end
          report_values(component, "component:" .. component_name)
        end
      end
    end
  end

  local managers = {}
  local function is_placed_item(actor)
    if not valid(managers[1]) then managers = DCT.find_all("BaquBuildManager") end
    for _, manager in ipairs(managers) do
      if valid(manager) then
        local ok, registered = pcall(function() return manager:IsRegistered(actor) end)
        if ok and registered then return true end
      end
    end
    return false
  end

  local function owner_of(actor)
    local current = actor
    for _ = 1, 4 do
      if not valid(current) then return nil end
      if is_placed_item(current) then return current end
      local parent = current:GetAttachParentActor()
      if not valid(parent) then parent = current:GetOwner() end
      current = parent
    end
    return nil
  end

  local function aimed()
    local pc = DCT.player()
    if not valid(pc) then return nil end
    local settings = DCT.settings("DCTBuildActionSettings")
    local reach = settings and settings.LookReach or 500
    local seen = trace(0, reach)
    local owner = seen and owner_of(seen)
    if owner then return owner end
    return trace(2, reach)
  end

  api.aimed = api.aimed or aimed
  api.is_placed_item = api.is_placed_item or is_placed_item
  api.owner_of = api.owner_of or owner_of
  api.selected = api.selected or function() return {} end

  local last_state
  local function poll_state()
    local pc = DCT.player()
    if not valid(pc) or not valid(pc.Builder) then return end
    local builder = pc.Builder
    local parts = {}
    pcall(function()
      DCT.object("/Script/BaquBuild.BaquBuilderComponent:GetPlacementState"):ForEachProperty(function(prop)
        parts[#parts + 1] = describe(builder:GetPlacementState(), prop, 0)
      end)
    end)
    pcall(function() parts[#parts + 1] = "session=" .. tostring(builder:IsSessionActive()) end)
    pcall(function() parts[#parts + 1] = "tool=" .. tostring(builder:GetTool()) end)
    local state = table.concat(parts, " | ")
    if state ~= last_state then
      last_state = state
      write("STATE " .. state)
    end
  end

  local function start_recording()
    recording, last_state = true, nil
    write("---- recording started ----")
    local pc = DCT.player()
    if not valid(pc) or not valid(pc.Builder) then
      write("no player yet: load a save first")
      recording = false
      return
    end
    list_class(pc.Builder:GetClass(), true)
    list_class(pc:GetClass(), false)
    local build_managers = DCT.find_all("BaquBuildManager")
    if valid(build_managers[1]) then list_class(build_managers[1]:GetClass(), true) end
    local actor = api.aimed()
    if actor then
      report_item(actor)
    else
      write("ITEM nothing in reach: look at a placed item before pressing Shift + J")
    end
    write("---- if investigating selling, sell a cheap disposable item, then press Shift + J again ----")
    local started = os.clock()
    DCT.every(250, function()
      if not recording or os.clock() - started > 90 then
        recording = false
        return true
      end
      local ok, err = pcall(poll_state)
      if not ok then write("STATE error: " .. tostring(err)) end
    end)
    DCT.log("recorder started; it will not sell anything by itself")
  end

  DCT.key("J", { "SHIFT" }, function()
    if recording then
      recording = false
      write("---- recording stopped ----")
      DCT.log("recording stopped: send sell_report.txt from the BetterTransformers mod folder")
    else
      lines = 0
      local file = io.open(path, "w")
      if file then file:close() end
      start_recording()
    end
  end)
end

return M
