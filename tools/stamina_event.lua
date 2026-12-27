
-- free_run: while nobody fights the player, a tiny effect gives back the stamina that running takes.
-- Anything missing or failing leaves FreeRun nil or "fight" on: running then costs what it always did.
-- Soulbrandt's seamless co-op edits the game's scripts as text and puts statements in front of its boss bar calls.
-- So those calls stay where and as the game has them, and nothing here may repeat them: 'return <such a call>' would not compile.
FREERUN_EVENT  = @EVENT@;
FREERUN_EFFECT = @EFFECT@;
FreeRun = nil;
FreeRun_g_Initialize = g_Initialize;
g_Initialize = function(proxy)
	FreeRun_g_Initialize(proxy);
	pcall( FreeRun_Start, proxy );
end

function FreeRun_Start(proxy)
	FreeRun = nil;
	local marks = io.open("@PATH@", "a");
	if marks == nil then return; end
	FreeRun = { marks = marks, size = marks:seek("end"), calm = 0, tick = 0, look = 0, free = false, boss = false, hello = 0, me = -1, heard = {} };
	proxy:LuaCall( FREERUN_EVENT, 1, "FreeRun_Net", everytime );
	proxy:NotNetMessage_begin();
		proxy:OnKeyTime2( FREERUN_EVENT, "FreeRun_Tick", 1.0, 0, 0, once );
	proxy:NotNetMessage_end();
end

-- the builder puts a call of this in front of each boss bar call: a boss's life bar is the first moment of his fight
function FreeRun_Boss(on)
	if FreeRun == nil then return; end
	FreeRun.boss = on;
	if on == true then FreeRun.free = false; else FreeRun.calm = 0; end
end

-- runs about 20 times a second: one stamina point back each time, every tenth time a look whether the fight is over
function FreeRun_Tick(proxy, param)
	if FreeRun == nil then return; end
	local next_param = 1;
	if param:GetParam3() == 1 then next_param = 0; end
	if proxy:IsAlive( 10000 ) == true then
		FreeRun_Step( proxy );
	else
		FreeRun.free = false;		-- dead, or no hero yet: no effect, no message, and a new count of peace afterwards
		FreeRun.calm = 0;
	end
	proxy:NotNetMessage_begin();
		proxy:OnKeyTime2( FREERUN_EVENT, "FreeRun_Tick", 0.05, 0, next_param, once );
	proxy:NotNetMessage_end();
end

function FreeRun_Step(proxy)
	FreeRun.tick = FreeRun.tick + 1;
	if FreeRun.tick >= 10 then
		FreeRun.tick = 0;
		if pcall( FreeRun_Look, proxy ) == false then FreeRun.free = false; end
	elseif FreeRun.free == true and FreeRun.marks:seek("end") ~= FreeRun.size then
		FreeRun.free = false;		-- a new mark: do not wait for the next look
	end
	if FreeRun.free == true then
		proxy:SetEventSpecialEffect_2( 10000, FREERUN_EFFECT );
	end
end

function FreeRun_Look(proxy)
	local size = FreeRun.marks:seek("end");
	FreeRun.look = FreeRun.look + 1;
	if size ~= FreeRun.size then
		FreeRun.size = size;
		FreeRun.calm = 0;
	else
		FreeRun.calm = FreeRun.calm + 1;
	end
	-- 5 looks without a mark: 2.5 to 5 seconds, always longer than the second between two marks of one enemy
	local free = size > 0 and FreeRun.calm >= 5 and FreeRun.boss == false;
	if proxy:IsInParty() == true then
		if FreeRun_Party( proxy, FreeRun.calm < 2 or FreeRun.boss ) == false then free = false; end
	else
		FreeRun.hello = 0;
		FreeRun.heard = {};
	end
	FreeRun.free = free;
end

-- With other players: each game runs the AI of its own share of the enemies, so each tells the others what it sees.
-- Free only while every other player's game answers, and never with a black phantom in the world.
function FreeRun_Party(proxy, fighting)
	local answered = false;
	for no, look in pairs( FreeRun.heard ) do
		if FreeRun.look - look <= 6 then answered = true; end
	end
	if answered == true or FreeRun.hello < 3 then
		FreeRun.hello = FreeRun.hello + 1;
		local word = 0;
		if fighting == true then word = 1; end
		proxy:LuaCallStartPlus( FREERUN_EVENT, 1, word );
	end
	if proxy:IsBlackGhost() == true then return false; end
	local others = 0;
	for no = 0, 3 do
		local kind = proxy:GetNetPlayerChrType( no );
		if kind == CHR_TYPE_BlackGhost then return false; end
		if kind >= 0 and no ~= FreeRun.me then
			others = others + 1;
			if FreeRun.heard[no] == nil or FreeRun.look - FreeRun.heard[no] > 6 then return false; end
		end
	end
	return others > 0;
end

function FreeRun_Net(proxy, param)
	if FreeRun == nil then return; end
	if param:IsNetMessage() == true then
		FreeRun.heard[ param:GetPlayID() ] = FreeRun.look;
		if param:GetParam3() == 1 then FreeRun.calm = 0; end
	else
		FreeRun.me = param:GetPlayID();
	end
end
