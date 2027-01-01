# elevon and flap tables in the DLL against nasa/*.csv, and the moment about the reference with deflections
param($K,$S)
. "$PSScriptRoot\ct.ps1" $K $S
$cs=$m.GetType('FARShuttleAerodynamicModel.ShuttleControlSurfaces');$np=$m.GetType('FARShuttleAerodynamicModel.NeutralSurfacePatch')
$gi2=$cs.GetMethod('GetIncrement',$b);$ga=$cs.GetMethod('GetAileron',$b);$nasa=Join-Path (Split-Path $PSScriptRoot) 'nasa'
$wrong=0;$n=0
foreach($f in 'elevon','flap'){foreach($q in @(('cn',5),('ca',6),('cm',7))){
 foreach($l in [IO.File]::ReadAllLines("$nasa\$($f)_$($q[0]).csv")|select -Skip 1){$c=$l.Split(',')|%{[double]::Parse($_,$inv)}
  $e=if($f -eq 'elevon'){$c[2]}else{0.0};$fl=if($f -eq 'flap'){$c[2]}else{0.0}
  $a=[object[]]([double]$c[0],[double]$c[1],[double]$e,[double]$e,[double]$fl,0.0,0.0,0.0);[void]$gi2.Invoke($null,$a);$n++
  if([Math]::Abs($a[$q[1]]-$c[3]*1e-5) -gt 1e-9){$wrong++}}}}
foreach($q in @(('cy',4),('cn',5),('cl',6))){
 foreach($l in [IO.File]::ReadAllLines("$nasa\aileron_$($q[0]).csv")|select -Skip 1){$c=$l.Split(',')|%{[double]::Parse($_,$inv)}
  $a=[object[]]([double]$c[0],[double]$c[1],[double]($c[2]+1),[double]($c[2]-1),0.0,0.0,0.0);[void]$ga.Invoke($null,$a);$n++
  if([Math]::Abs($a[$q[1]]-$c[3]*1e-5) -gt 1e-9){$wrong++}}}
"table points checked $n, wrong $wrong"
function inc($mm,$al,$l,$r,$f){$a=[object[]]([double]$mm,[double]$al,[double]$l,[double]$r,[double]$f,0.0,0.0,0.0);[void]$gi2.Invoke($null,$a);$a[5..7]}
foreach($q in (10,45,10,10,0),(5,50,20,20,0),(10,50,0,0,22.5),(10,45,10,-10,0),(10,58,10,10,15),(25,45,10,10,0),(5,100,10,10,0),([double]::NaN,40,10,10,0),(5,40,[double]::NaN,0,0)){"M$($q[0]) a$($q[1]) L$($q[2]) R$($q[3]) F$($q[4]) -> "+((inc @q|%{([double]$_).ToString('F5',$inv)}) -join ' ')}
# moment and force about the reference with an increment, through the DLL's own AddAtReference
$cp=$t.GetNestedType('CoefficientsPatch',$b);$fr=$cp.GetNestedType('Frame',$b);$add=$cp.GetMethod('AddAtReference',$b);[double]$mm1=0;[double]$ff1=0
$wt.SetValue($o,$true)
foreach($trial in 1..200){
 $R1=nm (vec ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5));$tmp=nm (vec ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5))
 $F1=nm (cr $R1 $tmp);$U1=cr $F1 $R1;$mach=.25+$rnd.NextDouble()*20;$aoa=-9.9+$rnd.NextDouble()*99.8;$ar=$aoa*[Math]::PI/180
 $vl=vec 0 ([Math]::Cos($ar)) ([Math]::Sin($ar));$v=lc $R1 0 $U1 $vl.y $F1 $vl.z;$pl=vec 0 1 0;$pw=$U1;$perp=nm (cr $F1 $pw);$lift=nm (cr $perp $v);$wc=vec 100 -50 20
 foreach($p in @(('ParallelInPlane',$pw),('ParallelInPlaneLocal',$pl),('perp',$perp),('liftDirection',$lift),('CurWingCentroid',$wc))){$st.GetField($p[0],$b).SetValue($sc,$p[1])}
 $post.Invoke($null,[object[]]($o,[double]$mach,[double]$ar));$c0=$st.GetField('Cl',$b).GetValue($sc);$d0=$st.GetField('Cd',$b).GetValue($sc)
 $i=inc $mach $aoa (-15+30*$rnd.NextDouble()) (-15+30*$rnd.NextDouble()) (-11+26*$rnd.NextDouble())
 $frame=[Activator]::CreateInstance($fr,$b,$null,[object[]]($sc,(vec 0.007 -7.268 0)),$null)
 [void]$add.Invoke($null,[object[]]($sc,$frame,[double]$ar,[double]$i[0],[double]$i[1],[double]$i[2]))
 $ac=$st.GetField('AerodynamicCenter',$b).GetValue($sc);$cl=$st.GetField('Cl',$b).GetValue($sc);$cd=$st.GetField('Cd',$b).GetValue($sc);$f=lc $lift $cl $v (-$cd) $R1 0
 $ref=lc (lc $R1 -0.007 $U1 (-5.79+7.268) $F1 0.575) 1 $wc 1 $R1 0;$cmGot=-(dt (cr (lc $ac 1 $ref -1 $R1 0) $f) $R1)/12.058
 $a=[object[]]([double]$mach,[double]$aoa,0.0,$false);[void]$gm.Invoke($null,$a);$mm1=[Math]::Max($mm1,[Math]::Abs($cmGot-$a[2]-$i[2]))
 # the change of force must be -normal along the belly and -axial along the nose
 $f0=lc $lift $c0 $v (-$d0) $R1 0;$df=lc $f 1 $f0 -1 $R1 0;$ff1=[Math]::Max($ff1,[Math]::Max([Math]::Abs((dt $df $F1)+$i[0]),[Math]::Abs((dt $df $U1)+$i[1])))
}
"with deflections: max moment error $mm1, max force error $ff1"
# the neutral patch: applied, and its accessors reach FAR's fields
$cst=$far.GetType('ferram4.FARControllableSurface');$pi=$gi.Invoke($null,[object[]]([Reflection.MethodBase]$cst.GetMethod('CalculateAoA',$b,$null,[Type[]]($vecType),$null)))
"CalculateAoA patched: pre $($pi.Prefixes.Count) finalizer $($pi.Finalizers.Count)"
$su=[Runtime.Serialization.FormatterServices]::GetUninitializedObject($cst);$cf=$cst.GetField('_ctrlScratchSlots',$b);$ct=$cf.FieldType.GetElementType();$arr2=[Array]::CreateInstance($ct,64);$c2=[Activator]::CreateInstance($ct,$true);$arr2.SetValue($c2,0);$cf.SetValue($su,$arr2)
$cst.GetField('maxdeflect',$b).SetValue($su,[single]15);$cst.GetField('pitchaxisDueToAoA',$b).SetValue($su,[single]10);$ct.GetField('AoAsign',$b).SetValue($c2,[Convert]::ChangeType(-1,$ct.GetField('AoAsign',$b).FieldType))
$ne=$np.GetMethod('Neutral',$b);"neutral at 40 deg, sign -1: $($ne.Invoke($null,[object[]]($su,[double]40))); past the limit: $($ne.Invoke($null,[object[]]($su,[double]-400)))"
$np.GetField('SetNormal',$b).GetValue($null).Invoke($su,(vec 0 0.1 0.9));$g=$np.GetField('GetNormal',$b).GetValue($null).Invoke($su);"normal round trip $($g.x) $($g.y) $($g.z)"
