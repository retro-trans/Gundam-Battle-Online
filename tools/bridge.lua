-- Flycast side of tools/emu.py. Runs Lua chunks from cmd.lua inside the vblank callback.
local M, I = flycast.memory, flycast.input
frame = 0
local job, wake, held, holdUntil = nil, 0, 0, 0
local uiJob
BTN = {A=4,B=2,X=1024,Y=512,START=8,UP=16,DOWN=32,LEFT=64,RIGHT=128}
function wait(n) wake = frame + n; coroutine.yield() end
function press(b, n)
  local m = 0; for k in b:gmatch('%w+') do m = m + BTN[k] end
  held = m; wait(n or 4); held = 0; I.releaseButtons(1, m); wait(4)
end
function r8(a) return M.read8(a) end
function r16(a) return M.read16(a) end
function r32(a) return M.read32(a) end
function w8(a,v) M.write8(a,v) end
function w16(a,v) M.write16(a,v) end
function w32(a,v) M.write32(a,v) end
function dump(path, a, n)
  local f = assert(io.open(path, 'wb')); local buf = {}
  for i = 0, n - 4, 4 do
    local v = M.read32(a + i)
    buf[#buf+1] = string.char(v % 256, math.floor(v/256) % 256, math.floor(v/65536) % 256, math.floor(v/16777216) % 256)
    if #buf == 4096 then f:write(table.concat(buf)); buf = {} end
  end
  f:write(table.concat(buf)); f:close()
end
function shot(path)   -- raw framebuffer + register header; emu.py converts to PNG
  local ctrl, sof1, sof2, size = r32(0xA05F8044), r32(0xA05F8050), r32(0xA05F8054), r32(0xA05F805C)
  local w = (size % 1024 + 1) * 4; local h = math.floor(size / 1024) % 1024 + 1
  local mod = math.floor(size / 1048576) % 1024
  local span = w + (mod - 1) * 4
  local f = assert(io.open(path .. '.hdr', 'w'))
  f:write(table.concat({ctrl, sof1, sof2, w, h, span, r32(0xA05F80D0)}, ' ')); f:close()
  dump(path .. '.f1', 0xA5000000 + sof1, span * h)
  dump(path .. '.f2', 0xA5000000 + sof2, span * h)
end
function state(op, slot) uiJob = {op, slot}; wait(60) end
local function reply(s)
  local f = io.open('reply.tmp', 'w'); f:write(s); f:close(); os.remove('reply.txt'); os.rename('reply.tmp', 'reply.txt')
end
local function vblank()
  frame = frame + 1
  if held > 0 then I.pressButtons(1, held) end
  if job then
    if frame < wake then return end
  else
    if frame % 2 == 1 then return end
    local f = io.open('cmd.lua', 'r'); if not f then return end
    local src = f:read('*a'); f:close(); os.remove('cmd.lua')
    local fn, e = (loadstring or load)(src); if not fn then reply('ERR ' .. e); return end
    job = coroutine.create(fn)
  end
  local ok, r = coroutine.resume(job)
  if not ok then job = nil; held = 0; reply('ERR ' .. tostring(r))
  elseif coroutine.status(job) == 'dead' then job = nil; reply('OK ' .. tostring(r)) end
end
local function overlay()
  if uiJob then local j = uiJob; uiJob = nil
    if j[1] == 'save' then flycast.emulator.saveState(j[2]) else flycast.emulator.loadState(j[2]) end end
end
flycast_callbacks = { vblank = vblank, overlay = overlay, start = function() local f=io.open('started','w'); f:write('1'); f:close() end }
