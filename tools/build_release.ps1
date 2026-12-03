# 정상 모드 배포 빌드 → release\ 에 업로드용 .bin + zip. 사용: powershell -ExecutionPolicy Bypass -File tools\build_release.ps1
$ErrorActionPreference = 'Stop'
$root   = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$sketch = Join-Path $root 'EpaperMonthDayClock'
$build  = Join-Path $root 'build'
$rel    = Join-Path $root 'release'
$cli    = 'C:\PRJ\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe'
$fqbn   = 'esp32:esp32:esp32c3:UploadSpeed=921600,CDCOnBoot=cdc,CPUFreq=160,FlashFreq=80,FlashMode=qio,FlashSize=4M,PartitionScheme=huge_app'
if (-not (Select-String (Join-Path $sketch 'config.h') -Pattern '^#define OFFLINE_TEST\s+0' -Quiet)) { throw 'config.h: OFFLINE_TEST 가 0 이 아님' }
& $cli core list
& $cli compile --jobs 0 --fqbn $fqbn --build-path $build $sketch
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
New-Item -ItemType Directory -Force $rel | Out-Null
$b = Join-Path $build 'EpaperMonthDayClock.ino'
Copy-Item "$b.merged.bin" (Join-Path $rel 'MANTIS_calendar_merged_0x0.bin') -Force
Copy-Item "$b.bootloader.bin" (Join-Path $rel 'bootloader_0x0.bin') -Force
Copy-Item "$b.partitions.bin" (Join-Path $rel 'partitions_0x8000.bin') -Force
Copy-Item (Join-Path $build 'boot_app0.bin') (Join-Path $rel 'boot_app0_0xe000.bin') -Force
Copy-Item "$b.bin" (Join-Path $rel 'app_0x10000.bin') -Force
Compress-Archive -Force (Join-Path $rel '*.bin') (Join-Path $root 'MANTIS_calendar_v1.2_hires_bin.zip')
Get-ChildItem $rel | ForEach-Object { '{0}  {1} bytes  {2}' -f $_.Name, $_.Length, (Get-FileHash $_.FullName).Hash }
