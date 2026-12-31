-- Project controller for headless Flycast: superset of the fork's tools/headless.lua
local emu, pad, cpu, mem = flycast.emulator, flycast.input, flycast.debug, flycast.memory
local B = {A=4,B=2,X=1024,Y=512,START=8,UP=16,DOWN=32,LEFT=64,RIGHT=128}
local function n(t) return assert(tonumber(t), "bad number "..tostring(t)) end
local function stop(h)
  if not h then return "" end
  return string.format("stop %s pc=0x%08x next=0x%08x %s", h.reason, h.pc, h.nextpc,
    h.address and string.format("addr=0x%08x val=%s", h.address, tostring(h.value)) or "")
end
local C = {}
function C.adv(a) return stop(emu.advance(n(a))) end
C.advance = C.adv
function C.press(b, f)            -- press A+B 4 ; R/L are triggers
  local mask, trig = 0, {}
  for k in b:gmatch("[^+]+") do
    if k=="R" then trig[#trig+1]=6 elseif k=="L" then trig[#trig+1]=5 else mask = mask + assert(B[k], k) end
  end
  for _,t in ipairs(trig) do pad.setAxis(1,t,65535) end
  if #trig>0 then emu.advance(4) end
  if mask>0 then pad.pressButtons(1,mask) end
  local h = emu.advance(n(f or 4))
  if mask>0 then pad.releaseButtons(1,mask) end
  for _,t in ipairs(trig) do pad.setAxis(1,t,0) end
  return stop(h)
end
function C.hold(b) pad.setAxis(1, assert(({L=5,R=6})[b], b), 65535) end      -- keep a trigger down until `release`
function C.release(b) pad.setAxis(1, assert(({L=5,R=6})[b], b), 0) end
function C.shot(p) emu.screenshot(p) end
function C.save(s) emu.saveState(n(s)) end
function C.load(s) emu.loadState(n(s)) end
function C.r32(a, c)
  local t = {}
  for i=0,n(c or 1)-1 do t[#t+1]=string.format("%08x", mem.read32(n(a)+i*4)) end
  return table.concat(t," ")
end
function C.w32(a, v) mem.write32(n(a), n(v)) end
function C.dump(a, len, path)
  local f = assert(io.open(path,"wb")); a=n(a)
  local t = {}
  for i=0,n(len)-1,4 do
    t[#t+1]=string.pack("<I4", mem.read32(a+i))
    if #t==4096 then f:write(table.concat(t)); t={} end
  end
  f:write(table.concat(t)); f:close()
end
function C.poke(a, path)
  local f = assert(io.open(path,"rb")); local d=f:read("a"); f:close(); a=n(a)
  local i=1
  while i+3<=#d do mem.write32(a+i-1,(string.unpack("<I4",d,i))); i=i+4 end
  while i<=#d do mem.write8(a+i-1,d:byte(i)); i=i+1 end
end
function C.reg(r, v) return string.format("0x%08x", v and cpu.reg(r,n(v)) or cpu.reg(r)) end
function C.regs()
  local t={} for k,v in pairs(cpu.registers()) do if k:match("^r%d+$") or k=="pc" or k=="pr" then t[#t+1]=k..string.format("=%x",v) end end
  table.sort(t) return table.concat(t," ")
end
C["break"] = function(a) return "id="..cpu.breakpoint(n(a)) end
function C.watch(m,a,s) return "id="..cpu.watch(n(a),n(s or 1),m) end
function C.del(i) cpu.remove(n(i)) end
function C.clear() cpu.clear() end
function C.step(c) return stop(cpu.step(n(c or 1))) end
io.stdout:setvbuf("no"); print("ready")
for line in io.lines() do
  if line=="quit" then print("ok") break end
  local w={} for x in line:gmatch("%S+") do w[#w+1]=x end
  local ok,r = pcall(function() return assert(C[w[1]],"unknown command")(table.unpack(w,2)) end)
  print((ok and "ok " or "error ")..tostring(r or ""):gsub("[\r\n]"," "))
end
