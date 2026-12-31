#!/bin/zsh
# 모드 빌드와 검사. 사용: zsh tools/test/run.sh [build|defs|logic]  (생략하면 모두). 중간 파일은 /tmp/ww_test에만 만든다.
export DOTNET_ROOT=~/.dotnet; D=~/.dotnet/dotnet; H=${0:A:h}; P=${H:h:h}; O=/tmp/ww_test; W=${1:-all}
R="$HOME/Library/Application Support/Steam/steamapps/common/RimWorld"; G="$R/RimWorld.app/Contents/MacOS"
mkdir -p $O/logic/{game/Data,game/Mods,game/app,save/Config}
mkdir -p $O/logic/game/Data/Core; cp -R "$R/Data/Core/About" $O/logic/game/Data/Core/; cp "$H/logic/ModsConfig.xml" $O/logic/save/Config/
b(){ $D build "$1" -c Release -nologo -v q -p:BaseIntermediateOutputPath=$O/obj_$2/ ${3:+-o} ${3:+$3} 2>&1 | grep -E "error|warning CS|Elapsed" | sort -u | head -40; }
[[ $W == (all|build) ]] && { echo "== build"; b "$P/WizardingWorld/Source/Magic/WizardingWorld.csproj" mod; }
[[ $W == (all|defs) ]] && { echo "== defs"; b "$H/defs/api.csproj" defs $O/defs; $D $O/defs/api.dll "$G" "$P/WizardingWorld" "$R/Data/Core/Defs"; }
[[ $W == (all|logic) ]] && { echo "== logic"; b "$H/logic/logic.csproj" logic $O/logicbin; $D $O/logicbin/logic.dll "$G" "$P/WizardingWorld/Defs/WW_Spells.xml"; }
true
