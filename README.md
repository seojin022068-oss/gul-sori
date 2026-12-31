# Sound Letter Sea (소리 글자 바다)

통영에서 찍은 사진과 현장 소리로 만든 웹입니다. "이 굴은 무엇을 듣고 자랐을까?"라는 질문에서 시작해, 소리로 굴을 키우고, 그 굴이 껍데기 더미 속 하나가 되고, 들은 시간이 형태로 바뀝니다.

- **Grow**: 소리로 굴을 키웁니다. 소리에 놀라면 껍데기를 닫고 멈추며, 그 자리가 줄로 남습니다.
- **Drift, Listen, Shape, Gather**: 소리가 작은 글자로 그린 물결, 지도, 낱말, 합주가 됩니다.
- **Form** (`#form`): 소리를 들려준 시간만큼 층이 쌓이는 입체입니다. CSV, STL, 파이썬, 그래스호퍼용 파일을 내려받을 수 있습니다.
- **Compose** (`#compose`): 녹음해 온 소리로 음악을 만듭니다.
- **Research** (`#research`): 이 작업이 말하려는 것, 쓴 자료, 출처입니다.

## 파일

- `index.html`: 화면과 프로그램 전부 (설치나 빌드 없음)
- `field/`: 현장 사진과 소리
- `tools/grow_form.py`: WAV 녹음이나 웹에서 받은 CSV로 같은 형태를 만드는 파이썬 (numpy 필요)
- `tools/grow_form_gh.py`: Rhino 8 Grasshopper의 Python 3 Script 컴포넌트용 (Rhino에서 직접 확인하기 전)
- `vercel.json`: Vercel에서 빌드 없이 그대로 올리는 설정

마이크 소리와 넣은 파일은 브라우저 안에서만 쓰이고 저장하거나 보내지 않습니다.
