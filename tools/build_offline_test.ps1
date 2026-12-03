# 테스트 모드 빌드: 지금 PC 시각(+여유 초)을 test_time.h 에 넣고 컴파일한다.
# 사용: powershell -ExecutionPolicy Bypass -File build_offline_test.ps1 [-LeadSec 60]
param([int]$LeadSec = 60)
$ErrorActionPreference = 'Stop'
$root   = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)   # 저장소 루트
$sketch = Join-Path $root 'EpaperMonthDayClock'
$build  = Join-Path $root 'build'
$cli    = 'C:\PRJ\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe'
$fqbn   = 'esp32:esp32:esp32c3:UploadSpeed=921600,CDCOnBoot=cdc,CPUFreq=160,FlashFreq=80,FlashMode=qio,FlashSize=4M,PartitionScheme=huge_app'

$epoch = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() + $LeadSec
$kst   = [DateTimeOffset]::FromUnixTimeSeconds($epoch).ToOffset([TimeSpan]::FromHours(9)).ToString('yyyy-MM-dd HH:mm:ss')
$h = @"
// 자동 생성 (build_offline_test.ps1). 직접 고치지 마세요.
#pragma once
#define TEST_EPOCH_UTC $epoch   // $kst KST
"@
[IO.File]::WriteAllText((Join-Path $sketch 'test_time.h'), $h, (New-Object Text.UTF8Encoding $false))
Write-Output "TEST_EPOCH_UTC=$epoch ($kst KST)"
& $cli compile --jobs 0 --fqbn $fqbn --build-path $build $sketch
exit $LASTEXITCODE
