-- OxTrainer is a private, opt-in testing menu. It is intentionally disabled in mod.json.
-- The first pass only wires controls with a supported ModKit API; unverified game-specific
-- debug flags and progression internals are not guessed or written blindly.

local cfg = DCT.config({ money_step = 100000 })
local menu

local function current_money()
  local ok, value = pcall(DCT.money)
  if ok and type(value) == "number" then return value end
  return "unavailable"
end

local function add_money(sign)
  local amount = math.max(1, math.floor(tonumber(cfg.money_step) or 100000))
  local ok, result
  if sign > 0 then
    ok, result = pcall(DCT.add_money, amount, "other")
  else
    ok, result = pcall(DCT.spend_money, amount, "other")
  end
  if ok and result == true then
    DCT.toast((sign > 0 and "+" or "-") .. tostring(amount) .. " money", "success")
  else
    DCT.toast("Money change failed (insufficient funds or host/save required)", "warning")
    DCT.warn("money action failed: %s", tostring(result))
  end
  if menu then menu:refresh() end
end

menu = DCT.ui.menu({
  title = "OxTrainer",
  subtitle = "Private testing tools · Shift+F7",
  width = 680,
  height = 620,
  build = function(m)
    m:section("Money")
    m:text("Current balance: " .. tostring(current_money()))
    m:stepper("Money per click", function() return cfg.money_step end, function(direction)
      cfg.money_step = math.max(1000, math.min(10000000, (tonumber(cfg.money_step) or 100000) + direction * 10000))
      DCT.save_config(cfg)
    end)
    m:item("Add money", "Uses the host-only ModKit money API", "+" .. tostring(cfg.money_step), function() add_money(1) end)
    m:item("Remove money", "Uses the host-only ModKit money API", "-" .. tostring(cfg.money_step), function() add_money(-1) end)

    m:section("Progression · API not verified yet")
    m:text("Tokens, token storage, XP and level controls will be added after their game APIs are identified.")

    m:section("Game testing · API not verified yet")
    m:text("Noclip, fly speed, HUD, maintenance, cable damage, viral launches and team morale are not changed yet.")

    m:section("ModKit tools")
    m:item("Reload mod data", "Reload ModKit data and patches", nil, function()
      local ok, result = pcall(DCT.reload)
      DCT.toast(ok and "Reload requested" or "Reload failed", ok and "success" or "warning")
      if not ok then DCT.warn("reload failed: %s", tostring(result)) end
    end)
    m:item("Log game state", "Write current level and money to the mod log", nil, function()
      DCT.log("test status: level=%s money=%s host=%s", tostring(DCT.level()), tostring(current_money()), tostring(DCT.has_authority()))
      DCT.toast("OxTrainer status written to UE4SS.log", "success")
    end)
  end,
})

DCT.key("F7", { "SHIFT" }, function()
  if menu:is_open() then
    menu:close()
  elseif not menu:open() then
    DCT.toast("Can't open OxTrainer while another menu is open", "warning")
  end
end)

DCT.log("loaded disabled-by-default private testing menu; use Shift+F7 in game when enabled")
