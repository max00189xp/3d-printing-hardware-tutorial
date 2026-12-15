$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$folder=Join-Path $PSScriptRoot 'work'
[void][System.IO.Directory]::CreateDirectory($folder)
$speech=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$speech.SelectVoice('Microsoft Yating')
$speech.Rate=1
$i=0
try {
  foreach($line in Get-Content -Encoding utf8 -LiteralPath (Join-Path $PSScriptRoot 'lesson.txt')){
    if(!$line -or $line.StartsWith('@')){continue}
    $path=Join-Path $folder ("line{0:D2}.wav" -f $i)
    $speech.SetOutputToWaveFile($path)
    $speech.Speak($line.Split('|')[-1])
    $speech.SetOutputToNull()
    $i++
  }
} finally {$speech.Dispose()}
Write-Output "Spoken lines $i"
