param($K,$S)
$src=Get-Content "$PSScriptRoot\check.ps1" -Raw
$i=$src.IndexOf('$post.Invoke($null,[object[]]($o,[double]10'); 
. ([scriptblock]::Create($src)) $K $S
$vecType=$far.GetType('ferram4.FARWingAerodynamicModel').GetField('localWingCentroid',$b).FieldType
function vec($x,$y,$z){[Activator]::CreateInstance($vecType,[object[]]([double]$x,[double]$y,[double]$z))}
function cr($a,$c){vec ($a.y*$c.z-$a.z*$c.y) ($a.z*$c.x-$a.x*$c.z) ($a.x*$c.y-$a.y*$c.x)}
function dt($a,$c){$a.x*$c.x+$a.y*$c.y+$a.z*$c.z}
function lc($p,$a,$q,$c,$r,$d){vec ($p.x*$a+$q.x*$c+$r.x*$d) ($p.y*$a+$q.y*$c+$r.y*$d) ($p.z*$a+$q.z*$c+$r.z*$d)}
function nm($a){$n=[Math]::Sqrt((dt $a $a));vec ($a.x/$n) ($a.y/$n) ($a.z/$n)}
$t.GetField('Muted',$b).SetValue($null,$false)
$w.GetField('localWingCentroid',$b).SetValue($o,(vec 0.007 -7.268 0))
$gm=$t.GetMethod('TryGetPitchingMoment');$rnd=New-Object Random 3
$wt=$t.GetField('withoutTank',$b);[double]$maxE=0;[double]$maxL=0;[double]$side=0
foreach($trial in 1..200){
 # random orthonormal axes, right x up = forward as (1,0,0)x(0,1,0)=(0,0,1)
 $R1=nm (vec ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5));$tmp=nm (vec ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5) ($rnd.NextDouble()-.5))
 $F1=nm (cr $R1 $tmp);$U1=cr $F1 $R1
 $mach=.25+$rnd.NextDouble()*25;$aoa=-9.9+$rnd.NextDouble()*59.8;$beta=if($trial%2){0}else{5};$ar=$aoa*[Math]::PI/180;$br=$beta*[Math]::PI/180
 $vl=vec ([Math]::Sin($br)*[Math]::Cos($ar)) ([Math]::Cos($br)*[Math]::Cos($ar)) ([Math]::Sin($ar))
 $v=lc $R1 $vl.x $U1 $vl.y $F1 $vl.z
 $pl=nm (vec $vl.x $vl.y 0);$pw=lc $R1 $pl.x $U1 $pl.y $F1 0;$perp=nm (cr $F1 $pw);$lift=nm (cr $perp $v)
 $wc=vec 100 -50 20
 foreach($p in @(('ParallelInPlane',$pw),('ParallelInPlaneLocal',$pl),('perp',$perp),('liftDirection',$lift),('CurWingCentroid',$wc))){$st.GetField($p[0],$b).SetValue($sc,$p[1])}
 $wt.SetValue($o,$true);$post.Invoke($null,[object[]]($o,[double]$mach,[double]$ar))
 $ac=$st.GetField('AerodynamicCenter',$b).GetValue($sc);$cl=$st.GetField('Cl',$b).GetValue($sc);$cd=$st.GetField('Cd',$b).GetValue($sc)
 $f=lc $lift $cl $v (-$cd) $R1 0
 $ref=lc (lc $R1 -0.007 $U1 (-5.79+7.268) $F1 0.575) 1 $wc 1 $R1 0
 $torq=cr (lc $ac 1 $ref -1 $R1 0) $f
 $a=[object[]]([double]$mach,[double]$aoa,0.0,$false);[void]$gm.Invoke($null,$a)
 $cmGot=-(dt $torq $R1)/12.058;$e=[Math]::Abs($cmGot-$a[2]);if($beta -eq 0){$maxE=[Math]::Max($maxE,$e)}else{$maxL=[Math]::Max($maxL,$e);$side=[Math]::Max($side,[Math]::Max([Math]::Abs((dt $torq $U1)),[Math]::Abs((dt $torq $F1)))/12.058)}
}
"moment about the reference: max error without sideslip $maxE, at 5 deg sideslip $maxL, roll/yaw leak $side"
$wt.SetValue($o,$false);$post.Invoke($null,[object[]]($o,[double]10,[double]0.5));$ac=$st.GetField('AerodynamicCenter',$b).GetValue($sc);"with tank: AC = $($ac.x) $($ac.y) $($ac.z) (centroid 100 -50 20)"
$a=[object[]]([double]10,[double]40,0.0,$true);[void]$gm.Invoke($null,$a);"NASA cm M10/40: $($a[2])"
