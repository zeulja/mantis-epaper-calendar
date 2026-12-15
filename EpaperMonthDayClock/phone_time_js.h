// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar
// v1.4: 설정 페이지(WiFiManager 첫 화면)에 넣는 스크립트.
//  페이지가 열리면 휴대폰의 현재 시각(Date.now, UTC ms)과 시간대(분)를 /settime 으로 보내 시계를 맞추고,
//  "Set clock from this phone" 버튼으로 다시 보낼 수 있다.
#pragma once
static const char PHONE_TIME_JS[] = R"JS(<script>
function mcSet(){var e=document.getElementById('mct');var x=new XMLHttpRequest();
x.open('GET','/settime?t='+Date.now()+'&z='+(-new Date().getTimezoneOffset()),true);
x.onload=function(){e.innerHTML=x.responseText};x.onerror=function(){e.innerHTML='Failed. Tap the button again.'};x.send();}
window.addEventListener('load',function(){if(location.pathname!='/')return;
var d=document.createElement('div');d.style.cssText='margin:14px 0;padding:10px;border:1px solid #1fa3ec;border-radius:.3rem;text-align:center';
d.innerHTML='<b>Calendar clock</b><br><span id=mct>Setting the clock from this phone...</span><br><br><button onclick=mcSet()>Set clock from this phone</button><br><small>No Wi-Fi? After &quot;Clock set&quot;, tap Exit.</small>';
(document.querySelector('.wrap')||document.body).appendChild(d);mcSet();});
</script>)JS";
