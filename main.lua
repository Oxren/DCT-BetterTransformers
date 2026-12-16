-- Better Transformers: apply the higher capacity only to our custom buildable.
-- The vanilla TransformerLarge actor and buildable are never changed.

local BUILDABLE_ID = "NOX400_AlignmentTest"
local TARGET_CAPACITY_KW = 400
local reported = setmetatable({}, { __mode = "k" })

local function valid(obj)
  if obj == nil then return false end
  local ok, result = pcall(DCT.valid, obj)
  return ok and result == true
end

local function apply_custom_capacity()
  local authority_ok, authority = pcall(DCT.has_authority)
  if not authority_ok or not authority then return end

  local ok, actors = pcall(DCT.placed, BUILDABLE_ID)
  if not ok or type(actors) ~= "table" then return end

  for _, actor in ipairs(actors) do
    if valid(actor) then
      local read_ok, current = pcall(DCT.get, actor, "CapacityKW")
      if not read_ok or tonumber(current) ~= TARGET_CAPACITY_KW then
        local set_ok, result = pcall(DCT.set, actor, "CapacityKW", TARGET_CAPACITY_KW)
        if set_ok and result ~= false then
          if not reported[actor] then
            reported[actor] = true
            DCT.log("set %s CapacityKW to %d", BUILDABLE_ID, TARGET_CAPACITY_KW)
          end
        elseif not reported[actor] then
          reported[actor] = true
          DCT.warn("could not set %s CapacityKW: %s", BUILDABLE_ID, tostring(result))
        end
      end
    end
  end
end

DCT.on("game_ready", apply_custom_capacity)
DCT.on("map_loaded", apply_custom_capacity)
DCT.every(500, function()
  apply_custom_capacity()
end)

local ok, recorder = pcall(require, "recorder")
if ok and type(recorder) == "table" and type(recorder.start) == "function" then
  local started, err = pcall(recorder.start)
  if not started then DCT.warn("diagnostic recorder did not start: %s", tostring(err)) end
else
  DCT.warn("diagnostic recorder could not be loaded: %s", tostring(recorder))
end

DCT.on("mods_loaded", function()
  DCT.log("loaded; custom %s transformers target %d kW; Shift+J runs the diagnostic recorder", BUILDABLE_ID, TARGET_CAPACITY_KW)
end)
