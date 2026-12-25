
-- free_run: every character's AI passes here about once a second. One that is fighting near the player leaves a mark.
function TopGoal_Update(ai, goal)
	pcall( FreeRun_Watch, ai );
	return GOAL_RESULT_Continue;
end
function FreeRun_Watch(ai)
	if FreeRun_Marks == nil then return; end
	if ai:IsBattleState() == true and ai:GetDist(TARGET_LOCALPLAYER) < 100 then
		FreeRun_Marks:write("f");
		FreeRun_Marks:flush();
	end
end
-- the first mark only says "this side works"; without it the event side never makes running free
pcall( function()
	FreeRun_Marks = io.open("@PATH@", "a");
	if FreeRun_Marks ~= nil then FreeRun_Marks:write("a"); FreeRun_Marks:flush(); end
end );
