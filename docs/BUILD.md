# 빌드 과정

제작에 쓴 도구를 참고용으로 공개합니다. **저장소만으로 바로 다시 빌드할 수는 없습니다.** 일본어 원문이 코드 안에 들어 있는 다음 스크립트와, 원본에서 뽑은 중간 자료를 뺐기 때문입니다.

`chkspb.py`, `corpus.py`, `dolstr.py`, `doltr.py`, `font.py`, `kbuild.py`, `mksrc.py`, `text.py`

에뮬레이터를 조작하는 점검용 스크립트도 넣지 않았습니다.

## 준비물
- Python 3.13, `numpy pillow opencv-python capstone keystone-engine pycryptodome`
- xdelta3
- 원본 일본판 ISO(README의 해시), 글꼴([FONT_CREDITS.md](FONT_CREDITS.md))

## 순서
1. 원본 ISO에서 `main.dol`과 파일을 뽑습니다.
2. `movko.py`·`movend.py`로 동영상 자막을 만듭니다.
3. `kbuild.py`가 번역문·글꼴·그림을 원래 형식으로 되돌립니다. 그림은 `imgko.py`가 그리고 `imgput.py`가 넣습니다.
4. `wbuild.py`가 원본 ISO에서 바뀐 구역만 풀어 고치고 다시 잠급니다.
5. `chkimg.py`로 되넣은 그림을, 별도 점검으로 대사 폭과 빠진 글자를 확인합니다.

```bash
xdelta3 -e -0 -S none -B 268435456 -s original.iso korean.iso SD_Gundam_Gashapon_Wars_Wii_KO_v1.0.xdelta
```
