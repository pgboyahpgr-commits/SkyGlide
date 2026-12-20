# Optional local Windows voice. These PCM samples stay in the build directory.
param([Parameter(Mandatory)][string]$Folder)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voice = $speaker.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'en' } | Select-Object -First 1
    if (!$voice) { Write-Host 'No English synthesis voice available.'; return }
    $speaker.SelectVoice($voice.VoiceInfo.Name)
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
    foreach ($words in 'open pictures','scroll down','show grid','hey sky glide','hey glide','hey glide, scroll down','hey sky glide, scroll down','go to sleep','stop listening',
      'open calculator','open notepad','open paint','open explorer','snap left','snap right',
      'scroll up','new tab','next tab','previous tab','close tab','zoom in','zoom out','volume up','volume down',
      'show desktop','maximize','minimize','open calculator then snap left then open notepad then snap right',
      'where is the search button','open outlook','send this email','open notepad then snap right') {
        $speaker.SetOutputToWaveFile("$Folder/$words.wav", $format)
        $speaker.Speak($words)
        $speaker.SetOutputToNull()
    }
} finally { $speaker.Dispose() }
