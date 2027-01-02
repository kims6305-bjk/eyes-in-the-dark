# 기종별로 연 기록

기종의 화면 크기와 엔진을 맞춘 브라우저(Playwright)로 첫 화면, 전주 한옥마을, 비자림을 열어 잰 값입니다. 실기기가 아닙니다. 실제 기기에서 본 것은 [갤럭시 노트9](device.md) 한 대입니다.

첫 화면, 이름을 부른 뒤, "놓쳤어요"를 누른 뒤, 여행을 담고 다시 연 뒤를 560가지로 확인했고 모두 통과했습니다(이 검사를 돌린 스크립트는 저장소에 넣지 않았습니다). 13기종을 바깥 화면과 눕힌 화면까지 16화면으로 열었습니다.

| 기종 | 엔진 | 화면 크기 | 옆으로 넘친 폭(px) | 부르기 전 이름 칸과 아래 막대 사이(px, 첫 방문과 다시 온 날 가운데 좁은 쪽) |
|---|---|---|---|---|
| iPhone SE | WebKit | 320x568 | 0 | 20 |
| iPhone SE 3세대 | WebKit | 375x667 | 0 | 20 |
| iPhone 16e | WebKit | 390x651 | 0 | 20 |
| iPhone 17 Pro | WebKit | 402x681 | 0 | 20 |
| iPhone 17 Pro Max | WebKit | 440x763 | 0 | 20 |
| iPhone 17 Pro (눕힘) | WebKit | 756x352 | 0 | 8 |
| Galaxy S24 | Chromium | 360x780 | 0 | 20 |
| Galaxy A55 | Chromium | 480x1040 | 0 | 20 |
| Galaxy Z Flip 7 | Chromium | 360x764 | 0 | 20 |
| Galaxy Z Flip 7 (바깥 화면) | Chromium | 474x448 | 0 | 8 |
| Galaxy Z Fold 7 (바깥 화면) | Chromium | 360x764 | 0 | 20 |
| Galaxy Z Fold 7 | Chromium | 984x1016 | 0 | 186 |
| Pixel 10 | Chromium | 360x732 | 0 | 20 |
| Pixel 10 Pro XL | Chromium | 448x921 | 0 | 20 |
| iPad Mini | WebKit | 768x1024 | 0 | 194 |
| iPad Pro 11 (눕힘) | WebKit | 1194x834 | 0 | 279 |

<img src="shots/devices.jpg" width="900" alt="기종별 첫 화면과 이름을 부른 화면">
