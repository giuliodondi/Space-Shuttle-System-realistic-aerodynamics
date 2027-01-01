param($K,$S)
$dirs="$K\KSP_x64_Data\Managed","$K\GameData\FerramAerospaceResearch\Plugins","$K\GameData\000_Harmony","$K\GameData\KSPCommunityFixes\Plugins"
# KSP's own mscorlib/System must not be loaded into this process
Add-Type -TypeDefinition @'
using System;using System.IO;using System.Reflection;
public static class Res{public static string[] D;public static string Extra;public static void On(){AppDomain.CurrentDomain.AssemblyResolve+=(o,e)=>{var n=new AssemblyName(e.Name).Name;if(n=="mscorlib"||n=="System"||n.StartsWith("System."))return null;if(n=="Scale_Redist")return Assembly.LoadFrom(Extra);foreach(var d in D){var p=Path.Combine(d,n+".dll");if(File.Exists(p))return Assembly.LoadFrom(p);}return null;};}}
'@
[Res]::D=$dirs;[Res]::Extra="$K\GameData\999_Scale_Redist.dll";[Res]::On()
$far=[Reflection.Assembly]::LoadFrom("$K\GameData\FerramAerospaceResearch\Plugins\FerramAerospaceResearch.dll")
$h=[Reflection.Assembly]::LoadFrom("$K\GameData\000_Harmony\0Harmony.dll")
$m=[Reflection.Assembly]::LoadFrom("$S\build\FARShuttleAerodynamicModel.dll")
$b=[Reflection.BindingFlags]'Instance,Static,Public,NonPublic'
$sim=$far.GetType('FerramAerospaceResearch.FARGUI.FAREditorGUI.Simulation.InstantConditionSim')
$gui=$far.GetType('FerramAerospaceResearch.FARGUI.FAREditorGUI.EditorGUI')
$sol=$sim.GetMethod('GetClCdCmSteady',$b);"solve: $sol"
"_instantSim type ok: " + ($gui.GetField('_instantSim',$b).FieldType -eq $sim)
"wings: $($sim.GetField('_wingAerodynamicModel',$b)) | Ready: $($sim.GetProperty('Ready',$b))"
$in=$sol.GetParameters()[0].ParameterType;$out=$sol.GetParameters()[1].ParameterType.GetElementType()
"input: "+(('alpha','machNumber'|%{"$_="+[bool]$in.GetField($_,$b)}) -join ' ')+" ctor "+[bool][Activator]::CreateInstance($in,$true)
"output: "+(('Cl','Cd','Cm','WingCl','WingCd','BodyCl','BodyCd'|%{"$_="+[bool]$out.GetField($_,$b)}) -join ' ')
$t=$m.GetType('ferram4.FARSpaceShuttleAerodynamicModel')
$inv=[Globalization.CultureInfo]::InvariantCulture
$tg=$t.GetMethod('TryGetCoefficients')
$rows=foreach($mach in $t.GetProperty('MachPoints').GetValue($null)){foreach($aoa in $t.GetProperty('AoAPoints').GetValue($null)){$a=[object[]]([double]$mach,[double]$aoa,0.0,0.0,$false);$ok=$tg.Invoke($null,$a);[string]::Format($inv,'{0},{1},{2},{3},{4}',$mach,$aoa,$ok,$a[2],$a[3])}}
$rows|Set-Content "$S\table_dump.csv" -Encoding ascii
foreach($q in (24,40),(8.5,34),(0.2,5),(0.25,5),(31,5),(5,51),(5,49.999),(5,50.001),(10,60),(3,89.9),(5,91),([double]::NaN,5)){$a=[object[]]([double]$q[0],[double]$q[1],0.0,0.0,$false);"query $($q -join '/') -> $($tg.Invoke($null,$a)) $($a[2].ToString('F4',$inv)) $($a[3].ToString('F4',$inv))"}
try{
 $hi=[Activator]::CreateInstance($h.GetType('HarmonyLib.Harmony'),'test')
 $hi.PatchAll($m)
 $w=$far.GetType('ferram4.FARWingAerodynamicModel')
 $gi=$h.GetType('HarmonyLib.Harmony').GetMethod('GetPatchInfo')
 foreach($n in 'CalculateCoefficients','CalculateAerodynamicCenter'){$pi=$gi.Invoke($null,@($w.GetMethod($n,$b)));"$n patched: pre $($pi.Prefixes.Count) post $($pi.Postfixes.Count)"}
 $o=[Runtime.Serialization.FormatterServices]::GetUninitializedObject($t)
 $sf=$w.GetField('_scratchSlots',$b);$st=$far.GetType('ferram4.WingScratch');if(!$st){$st=$sf.FieldType.GetElementType()}
 $arr=[Array]::CreateInstance($st,64);$sc=[Activator]::CreateInstance($st,$true);$arr.SetValue($sc,0);$sf.SetValue($o,$arr)
 $post=$t.GetNestedType('CoefficientsPatch',$b).GetMethod('Postfix',$b)
 $post.Invoke($null,[object[]]($o,[double]10,[double](50*[Math]::PI/180)))
 "postfix M10 a50: Cl $($st.GetField('Cl',$b).GetValue($sc)) Cd $($st.GetField('Cd',$b).GetValue($sc))"
 $t.GetField('Muted',$b).SetValue($null,$true);$post.Invoke($null,[object[]]($o,[double]10,[double]0.5));"muted Cl $($st.GetField('Cl',$b).GetValue($sc))"
}catch{"PATCH TEST: "+$_.Exception.ToString()}
