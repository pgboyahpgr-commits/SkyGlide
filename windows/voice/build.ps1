param([Parameter(Mandatory)][string]$WhisperSource)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path $WhisperSource).Path
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$out = "$root/dist/Windows"
$build = "$root/dist/voice-build"
$sha = '422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898'
$pin = git -C $source rev-parse HEAD
if ($LASTEXITCODE -or $pin -ne '4979e04f5dcaccb36057e059bbaed8a2f5288315') { throw 'Use whisper.cpp v1.8.2' }
cmake -S $PSScriptRoot -B $build -A x64 "-DWHISPER_SOURCE=$($source.Replace('\','/'))" -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF
if ($LASTEXITCODE) { throw 'Voice configuration failed' }
cmake --build $build --config Release --target SkyVoice QuietCapture --parallel 4
if ($LASTEXITCODE) { throw 'Voice compilation failed' }
$model = "$build/ggml-base-q5_1.bin"
if (!(Test-Path $model) -or (Get-FileHash $model).Hash -ne $sha) {
    curl.exe --fail --silent --show-error --proto '=https' --proto-redir '=https' -L --retry 3 --max-time 240 -o $model 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base-q5_1.bin?download=true'
    if ($LASTEXITCODE -or (Get-FileHash $model).Hash -ne $sha) { throw 'Speech model download or checksum failed' }
}
Copy-Item "$build/Release/SkyVoice.dll",$model,"$PSScriptRoot/Whisper-LICENSE.txt" -Destination $out
Copy-Item "$source/LICENSE" "$out/whisper.cpp-LICENSE.txt"
powershell.exe -NoProfile -NonInteractive -File "$PSScriptRoot/fixtures.ps1" -Folder $build
if ($LASTEXITCODE) { throw 'Speech fixture creation failed' }
python "$root/tests/voice.py" $out "$source/samples/jfk.wav" $build
if ($LASTEXITCODE) { throw 'Bundled speech recognition failed' }
