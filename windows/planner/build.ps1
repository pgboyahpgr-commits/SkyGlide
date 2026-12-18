param([Parameter(Mandatory)][string]$LlamaSource)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path $LlamaSource).Path
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$out = "$root/dist/Windows"
$build = "$root/dist/planner-build"
$repo = 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve'
$weights = 'qwen2.5-0.5b-instruct-q4_k_m.gguf'
$pin = git -C $source rev-parse HEAD
if ($LASTEXITCODE -or $pin -ne '60199339bcff9092dd7273d371b52308c85a92de') { throw 'Use pinned llama.cpp b11000' }
cmake -S $PSScriptRoot -B $build -A x64 "-DLLAMA_SOURCE=$($source.Replace('\','/'))"
if ($LASTEXITCODE) { throw 'Planner configuration failed' }
cmake --build $build --config Release --target SkyPlan --parallel 6
if ($LASTEXITCODE) { throw 'Planner compilation failed' }
function Get-VerifiedFile([string]$Url, [string]$Path, [string]$Sha) {
    if ((Test-Path $Path) -and (Get-FileHash $Path).Hash -eq $Sha) { return }
    $temp = "$Path.download"
    curl.exe --fail --silent --show-error --proto '=https' --proto-redir '=https' -L --retry 2 --max-time 360 -o $temp $Url
    if ($LASTEXITCODE -or (Get-FileHash $temp).Hash -ne $Sha) { throw "Planner bundle checksum failed: $Path" }
    Move-Item $temp $Path -Force
}
Get-VerifiedFile "$repo/6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e/$weights" "$build/$weights" '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'
Get-VerifiedFile "$repo/9217f5db79a29953eb74d5343926648285ec7e67/LICENSE" "$build/Qwen2.5-LICENSE.txt" '832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e'
New-Item -ItemType Directory -Path $out -Force | Out-Null
Copy-Item "$build/Release/SkyPlan.exe","$build/$weights","$build/Qwen2.5-LICENSE.txt" -Destination $out
Copy-Item "$source/LICENSE" "$out/llama.cpp-LICENSE.txt"
python "$root/tests/bundled_planner.py" "$out/SkyPlan.exe" "$out/$weights"
if ($LASTEXITCODE) { throw 'Bundled navigation model test failed' }
