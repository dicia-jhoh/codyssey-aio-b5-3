<div align="center">

# 🌳 Mini Git

### 커밋을 이어 붙여 「가계도」를 만들고, 찾아보기로 검색하고, 지하철처럼 최단 경로를 찾는 작은 Git

![Mission](https://img.shields.io/badge/Mission-B5--2%20%C2%B7%20185009-222222)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Stdlib](https://img.shields.io/badge/Dependencies-stdlib%20only-6A6A6A)
![Tests](https://img.shields.io/badge/unittest-88%20passed-2EA44F)
![Sort API](https://img.shields.io/badge/sorted%20%C2%B7%20.sort%20%C2%B7%20heapq%20%C2%B7%20bisect-0%20calls%20(AST)-FF385C)
![Bonus](https://img.shields.io/badge/Bonus-3%2F3-FF385C)

경남 AI/SW 기초 · 자료구조와 알고리즘

| 커밋 그래프(DAG) | 역색인 | 최단 경로 |
|:---:|:---:|:---:|
| `a1b2c3` ← `d4e5f6`<br>`a1b2c3` ← `g7h8i9` | `login` → `d4e5f6`<br>`alice` → `a1b2c3`, `d4e5f6`, `g7h8i9` | `PATH a1b2c3 g7h8i9`<br>→ `a1b2c3 -> g7h8i9` |

</div>

---

## 🧒 쉽게 말하면

> **사진 앨범의 가계도**를 떠올리자. 사진(커밋)마다 「이 사진은 어느 사진 다음에 찍었나」(부모)를 적어 둔다.
> 길이 두 갈래로 나뉘면(브랜치) 가지가 생기고, 다시 합치면(merge) 부모가 둘인 사진이 생긴다.
> 이 프로그램은 그 가계도를 만들고, **책 뒤의 찾아보기**처럼 단어로 사진을 바로 찾고,
> **지하철 노선도**에서 두 역 사이 가장 적게 갈아타는 길을 찾듯 두 커밋 사이의 최단 경로를 찾는다.

| 일상 | Mini Git | 명령 |
|---|---|---|
| 사진 한 장 + 「앞 사진」 메모 | 커밋(부모 hash 를 기억) | `COMMIT "메시지"` |
| 가계도에서 갈라진 가지 | 브랜치 | `BRANCH`, `SWITCH` |
| 할아버지·증조할아버지 다 찾기 | 조상 탐색 | `ANCESTORS` |
| 지하철 최소 정거장 길 | 최단 경로(BFS) | `PATH` |
| 책 맨 뒤 「찾아보기」 | 역색인 | `SEARCH` |
| 출석부를 이름순·날짜순으로 다시 정리 | 직접 만든 병합 정렬 | `LOG --sort-by=…` |

> [!TIP]
> **처음이면 [준비물](#-준비물) → [따라 하기](#-따라-하기) 두 절만 보면 된다.** 그 아래 1~5절은 과제 채점용 기록(구현 위치·근거·실행 증거)이다.

## 📚 목차
- 처음 하는 사람: [쉽게 말하면](#-쉽게-말하면) · [준비물](#-준비물) · [따라 하기](#-따라-하기) · [용어 사전](#-용어-사전)
- 과제 기록: [1. CLI 공통 규칙](#1-cli-공통-규칙) · [2. 커밋 그래프](#2-커밋-그래프) · [3. 역색인](#3-역색인) · [4. 정렬 알고리즘 직접 구현](#4-정렬-알고리즘-직접-구현) · [5. 명령어 기능](#5-명령어-기능) · [보너스](#-보너스) · [설명](#-설명) · [이렇게 해석했다](#-이렇게-해석했다) · [코드 리뷰로 고친 것](#-코드-리뷰로-고친-것) · [파일 구성](#-파일-구성)

## 🧰 준비물
아무것도 몰라도 된다. 아래 세 가지만 있으면 된다.

| 필요한 것 | 어떻게 확인하나 | 없으면 |
|---|---|---|
| 💻 컴퓨터 1대 | Windows · macOS · Linux 아무거나 | — |
| ⌨️ 터미널(글자로 명령을 치는 창) | Windows: 시작 메뉴에서 `PowerShell` 검색 · macOS: `⌘ + Space` → `터미널` · Linux: `Ctrl + Alt + T` | 모든 컴퓨터에 이미 들어 있다 |
| 🐍 Python 3.10 이상 | 터미널에 `python3 --version`(Windows 는 `python --version`) → `Python 3.12.4` 처럼 3.10 이상 숫자가 나오면 OK | [python.org](https://www.python.org/downloads/) 에서 받아 설치. Windows 는 설치 첫 화면의 **「Add python.exe to PATH」를 꼭 체크** |

- 추가로 설치할 것(라이브러리)은 **없다**. 파이썬에 처음부터 들어 있는 기능만 쓴다.
- 이 문서의 명령은 macOS·Linux 기준으로 `python3` 라고 썼다. **Windows 에서는 `python3` 대신 `python` 이라고 친다.**
- 실제로 돌려 본 환경: Linux(Arch 계열) · Python 3.14.8, 테스트는 Python 3.12.15 에서도 통과.

## 🚶 따라 하기
천천히 해도 15분이면 끝난다. 각 단계마다 **칠 것 → 나와야 하는 화면 → 무슨 뜻인지 → 안 되면** 순서로 적었다.
3~13단계는 **프로그램 하나를 켜 둔 채로 이어서** 친다(끄면 기록이 사라진다 — 메모리에만 저장하기 때문).

1. **파일을 받는다.**
   GitHub 저장소 페이지에서 초록색 **[Code]** 버튼 → **[Download ZIP]** 을 누르고, 받은 ZIP 파일의 압축을 푼다.
   Git 을 쓸 줄 알면 `git clone <저장소 주소>` 도 된다. (지금은 GitHub 에 올리기 전 초안이라, 올린 뒤 이 자리에 주소가 들어간다.)
   🆘 압축을 풀면 폴더 안에 또 폴더가 있을 수 있다. `main.py` 가 보이는 폴더가 진짜 폴더다.

2. **터미널에서 그 폴더로 들어간다.** `cd ` 까지 치고(뒤에 빈칸 하나), 압축을 푼 폴더를 터미널 창으로 **끌어다 놓으면** 경로가 자동으로 써진다. 그다음 Enter.
   들어왔는지 확인하려고 파일 목록을 본다.
   ```bash
   # 파일 목록 보기 (Windows PowerShell 에서도 ls 가 된다)
   ls
   ```
   👀 아래 이름들이 보이면 성공이다.
   ```text
   examples  main.py  minigit  README.md  tests
   ```
   🆘 `main.py` 가 안 보이면 다른 폴더에 있는 것이다. 1단계에서 압축 푼 폴더를 다시 끌어다 놓는다.

3. **프로그램을 켠다.** `--demo` 를 붙이면 hash 와 시각이 과제 예시와 똑같이 나온다(따라 하기 화면과 글자까지 같게 하려고).
   ```bash
   # 예시 재현 모드로 켜기 (Windows 는 python main.py --demo)
   python3 main.py --demo
   ```
   👀 아래처럼 `mini-git>` 가 나오고 커서가 깜빡이면 성공이다. 이제 이 뒤에 명령을 친다.
   ```text
   mini-git>
   ```
   💬 `mini-git>` 는 「명령을 기다리는 중」이라는 표시(프롬프트)다. 명령은 대문자·소문자 아무렇게나 쳐도 된다.
   🆘 `python3: command not found` 가 나오면 `python main.py --demo` 로 다시 친다. 그래도 안 되면 준비물 표대로 설치한다.

4. **저장소를 만들고 첫 커밋을 한다.** 한 줄 치고 Enter, 또 한 줄 치고 Enter.
   ```text
   init "Alice"
   commit "Initial commit"
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> init "Alice"
   Initialized repository.
   Current branch: main
   Current user: Alice

   mini-git> commit "Initial commit"
   [main a1b2c3] Initial commit
   ```
   💬 `init` 은 「앨범을 새로 펴고 내 이름(Alice)을 적는다」. `commit` 은 사진 한 장을 붙이는 것이고, `a1b2c3` 가 그 사진의 고유 번호(hash)다.
   공백이 든 글은 **큰따옴표로 감싼다** — `"Initial commit"`.
   🆘 `Not a repository. Run INIT <user_name> first.` 가 나오면 `init` 을 먼저 안 친 것이다.

5. **가지(브랜치)를 만들어 양쪽에 커밋한다.** 아래 다섯 줄을 차례로 친다.
   ```text
   branch feature
   switch feature
   commit "Add login feature"
   switch main
   commit "Add payment feature"
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> branch feature
   Created branch: feature

   mini-git> switch feature
   Switched to branch: feature

   mini-git> commit "Add login feature"
   [feature d4e5f6] Add login feature

   mini-git> switch main
   Switched to branch: main

   mini-git> commit "Add payment feature"
   [main g7h8i9] Add payment feature
   ```
   💬 `a1b2c3` 에서 길이 두 갈래로 나뉘었다: `feature` 쪽에 `d4e5f6`, `main` 쪽에 `g7h8i9`. 둘 다 부모가 `a1b2c3` 이다.
   🆘 `Unknown branch: featrue` 처럼 나오면 브랜치 이름 오타다.

6. **기록을 본다 — 부모가 항상 먼저 나온다.**
   ```text
   log
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> log
   commit a1b2c3 (Alice, 2024-01-15 09:00:00) [main]
   Initial commit
   commit d4e5f6 (Alice, 2024-01-15 09:15:00) [feature]
   Add login feature
   commit g7h8i9 (Alice, 2024-01-15 09:30:00) [main]
   Add payment feature
   ```
   💬 커밋마다 hash · 작성자 · 시각 · 만든 브랜치 · 메시지가 보인다. 부모 `a1b2c3` 가 두 자식보다 먼저 나왔다(위상 정렬).

7. **두 커밋 사이 길을 찾고, 단어로 검색한다.**
   ```text
   path a1b2c3 g7h8i9
   search "login"
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> path a1b2c3 g7h8i9
   Path: a1b2c3 -> g7h8i9

   mini-git> search "login"
   Found 1 commit:

   - d4e5f6: Add login feature
   ```
   💬 `a1b2c3` 와 `g7h8i9` 는 부모-자식이라 한 걸음이다. `login` 이 들어간 메시지는 `d4e5f6` 하나다.

8. **작성자 순으로 정렬해 본다.** 여기까지가 과제 「결과 예시」와 **한 글자도 다르지 않은** 부분이다.
   ```text
   log --sort-by=author
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> log --sort-by=author
   commit a1b2c3 (Alice, 2024-01-15 09:00:00)
   Initial commit
   commit d4e5f6 (Alice, 2024-01-15 09:15:00)
   Add login feature
   commit g7h8i9 (Alice, 2024-01-15 09:30:00)
   Add payment feature
   ```
   💬 지금은 작성자가 Alice 한 명이라 순서가 그대로다. 다음 단계에서 Bob 을 데려온다.

9. **다른 사람(Bob)으로 커밋하고, 다시 Alice 로 돌아와 가지를 합친다(merge).**
   `init` 을 다시 치면 기록은 그대로 두고 **현재 사용자만 바뀐다.**
   ```text
   init "Bob"
   commit "Add payment tests"
   init "Alice"
   switch feature
   commit "Fix login bug"
   switch main
   merge feature
   ```
   👀 나와야 하는 화면:
   ```text
   mini-git> init "Bob"
   Reinitialized existing repository.
   Current branch: main
   Current user: Bob

   mini-git> commit "Add payment tests"
   [main j1k2l3] Add payment tests

   mini-git> init "Alice"
   Reinitialized existing repository.
   Current branch: main
   Current user: Alice

   mini-git> switch feature
   Switched to branch: feature

   mini-git> commit "Fix login bug"
   [feature m4n5o6] Fix login bug

   mini-git> switch main
   Switched to branch: main

   mini-git> merge feature
   [main p7q8r9] Merge branch 'feature' into main
   Parents: j1k2l3 m4n5o6
   ```
   💬 `p7q8r9` 는 **부모가 둘**(`j1k2l3`, `m4n5o6`)인 커밋이다. 이제 그래프가 나무(트리)가 아니라 다이아몬드 모양이 된다 — 이게 DAG 다.
   🆘 `Already up to date.` 가 나오면 이미 합친 가지다.

10. **합친 뒤의 기록과 조상을 본다.**
    ```text
    log
    ancestors p7q8r9
    ```
    👀 나와야 하는 화면:
    ```text
    mini-git> log
    commit a1b2c3 (Alice, 2024-01-15 09:00:00) [main]
    Initial commit
    commit d4e5f6 (Alice, 2024-01-15 09:15:00) [feature]
    Add login feature
    commit g7h8i9 (Alice, 2024-01-15 09:30:00) [main]
    Add payment feature
    commit j1k2l3 (Bob, 2024-01-15 09:45:00) [main]
    Add payment tests
    commit m4n5o6 (Alice, 2024-01-15 10:00:00) [feature]
    Fix login bug
    commit p7q8r9 (Alice, 2024-01-15 10:15:00) [main]
    Merge: j1k2l3 m4n5o6
    Merge branch 'feature' into main

    mini-git> ancestors p7q8r9
    Ancestors of p7q8r9: 5 commits

    - j1k2l3: Add payment tests
    - m4n5o6: Fix login bug
    - g7h8i9: Add payment feature
    - d4e5f6: Add login feature
    - a1b2c3: Initial commit
    ```
    💬 merge 커밋 `p7q8r9` 는 두 부모(`j1k2l3`, `m4n5o6`)가 다 나온 **뒤에** 나온다. 조상은 가까운 것부터 5개 전부 — `a1b2c3` 는 두 길로 닿지만 한 번만 나온다.

11. **길이 두 개일 때 어느 길을 고르나 본다.**
    ```text
    path d4e5f6 g7h8i9
    path a1b2c3 p7q8r9
    ```
    👀 나와야 하는 화면:
    ```text
    mini-git> path d4e5f6 g7h8i9
    Path: d4e5f6 -> a1b2c3 -> g7h8i9

    mini-git> path a1b2c3 p7q8r9
    Path: a1b2c3 -> d4e5f6 -> m4n5o6 -> p7q8r9
    ```
    💬 첫 줄: 형제끼리는 부모 `a1b2c3` 를 거쳐 간다(화살표 방향은 무시). 둘째 줄: `a1b2c3 → p7q8r9` 는 `d4e5f6` 쪽 길과 `g7h8i9` 쪽 길이 **둘 다 3걸음**이다.
    이때는 길을 글자로 썼을 때 사전에서 먼저 나오는 쪽(`d…` < `g…`)을 고른다.

12. **검색과 정렬을 다시 해 본다.**
    ```text
    search login
    search "LOGIN bug"
    search --author=bob
    log --sort-by=date
    log --sort-by=author
    ```
    👀 나와야 하는 화면(정렬 둘은 `<details>` 의 전체 출력 참고 — 핵심만 옮겼다):
    ```text
    mini-git> search login
    Found 2 commits:

    - d4e5f6: Add login feature
    - m4n5o6: Fix login bug

    mini-git> search "LOGIN bug"
    Found 1 commit:

    - m4n5o6: Fix login bug

    mini-git> search --author=bob
    Found 1 commit:

    - j1k2l3: Add payment tests
    ```
    날짜순은 `a1b2c3 d4e5f6 g7h8i9 j1k2l3 m4n5o6 p7q8r9`, 작성자순은 **Alice 5개(시간 순서 그대로) → Bob 1개**다.
    ```text
    mini-git> log --sort-by=author
    commit a1b2c3 (Alice, 2024-01-15 09:00:00)
    Initial commit
    commit d4e5f6 (Alice, 2024-01-15 09:15:00)
    Add login feature
    commit g7h8i9 (Alice, 2024-01-15 09:30:00)
    Add payment feature
    commit m4n5o6 (Alice, 2024-01-15 10:00:00)
    Fix login bug
    commit p7q8r9 (Alice, 2024-01-15 10:15:00)
    Merge: j1k2l3 m4n5o6
    Merge branch 'feature' into main
    commit j1k2l3 (Bob, 2024-01-15 09:45:00)
    Add payment tests
    ```
    💬 검색은 대문자·소문자를 가리지 않는다. 단어를 여러 개 주면(`"LOGIN bug"`) **모두 들어간** 커밋만 나온다.
    작성자순에서 Alice 의 커밋끼리는 원래(시간) 순서가 지켜졌다 — 정렬이 **안정**하다는 증거다.

13. **일부러 틀려 본다.** 프로그램이 꺼지지 않고 한 줄짜리 오류만 알려 주면 성공이다.
    ```text
    SWITCH dev
    ancestors zzz999
    commit "oops
    log --sort-by=size
    hello
    exit
    ```
    👀 나와야 하는 화면:
    ```text
    mini-git> SWITCH dev
    Unknown branch: dev

    mini-git> ancestors zzz999
    Unknown commit: zzz999

    mini-git> commit "oops
    Invalid args

    mini-git> log --sort-by=size
    Invalid args

    mini-git> hello
    Unknown command: hello (type HELP)

    mini-git> exit
    Bye.
    ```
    💬 따옴표를 닫지 않았거나(`"oops`) 없는 옵션 값(`size`)이면 `Invalid args` 다. `exit`(또는 `quit`)로 끝낸다. `help` 를 치면 명령 목록이 나온다.

14. **이어지지 않은 두 커밋 — `No path`.** 프로그램을 **새로 켜고**(`python3 main.py --demo`) 아래를 친다.
    첫 커밋 **전에** 브랜치를 만들면, 그 브랜치의 첫 커밋은 부모 없는 새 뿌리가 된다.
    ```text
    init Alice
    branch other
    commit "main root"
    switch other
    commit "other root"
    path a1b2c3 d4e5f6
    exit
    ```
    👀 마지막 부분이 이렇게 나오면 성공이다.
    ```text
    mini-git> commit "other root"
    [other d4e5f6] other root

    mini-git> path a1b2c3 d4e5f6
    No path
    ```
    💬 두 커밋은 서로 다른 뿌리라 어떤 간선으로도 이어지지 않는다.

15. **(한 번에) 명령 파일로 돌리기.** 3~13단계 명령을 `examples/full_session.txt` 에 적어 두었다. 손으로 치는 대신 파일을 흘려 넣을 수 있다.
    ```bash
    # macOS·Linux (Windows PowerShell 은 아래 줄)
    python3 main.py --demo < examples/full_session.txt
    # Windows PowerShell
    Get-Content examples\full_session.txt | python main.py --demo
    ```
    👀 3~13단계 화면이 한꺼번에 나온다. 파일로 넣으면 친 명령도 `mini-git>` 옆에 같이 찍힌다.
    과제 예시 부분만 보려면 `examples/mission_example.txt`, `No path` 는 `examples/no_path.txt` 를 넣는다.

16. **테스트를 돌린다.** 과제 예시 재현·에러 문구·정렬·그래프를 자동으로 확인한다.
    ```bash
    # 테스트 88개 실행
    python3 -m unittest
    ```
    👀 마지막 줄이 이렇게 나오면 성공이다(시간 숫자는 컴퓨터마다 다르다).
    ```text
    Ran 88 tests in 0.094s

    OK
    ```
    🆘 `No module named minigit` 이 나오면 2단계 폴더(`main.py` 가 있는 곳)에서 친 게 아니다.

17. **끝!** `--demo` 없이 `python3 main.py` 로 켜면 hash 가 진짜 Git 처럼 매번 다른 7글자(`d9ab07f` 등)로 나오고, 시각도 지금 시각이 된다.
    더 궁금하면 아래 [2. 커밋 그래프](#2-커밋-그래프)와 [설명](#-설명)을 읽는다.

<details>
<summary><b>3~13단계 전체 출력 펼치기</b> — <code>python3 main.py --demo &lt; examples/full_session.txt</code></summary>

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice

mini-git> commit "Initial commit"
[main a1b2c3] Initial commit

mini-git> branch feature
Created branch: feature

mini-git> switch feature
Switched to branch: feature

mini-git> commit "Add login feature"
[feature d4e5f6] Add login feature

mini-git> switch main
Switched to branch: main

mini-git> commit "Add payment feature"
[main g7h8i9] Add payment feature

mini-git> log
commit a1b2c3 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00) [feature]
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00) [main]
Add payment feature

mini-git> path a1b2c3 g7h8i9
Path: a1b2c3 -> g7h8i9

mini-git> search "login"
Found 1 commit:

- d4e5f6: Add login feature

mini-git> log --sort-by=author
commit a1b2c3 (Alice, 2024-01-15 09:00:00)
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00)
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00)
Add payment feature

mini-git> init "Bob"
Reinitialized existing repository.
Current branch: main
Current user: Bob

mini-git> commit "Add payment tests"
[main j1k2l3] Add payment tests

mini-git> init "Alice"
Reinitialized existing repository.
Current branch: main
Current user: Alice

mini-git> switch feature
Switched to branch: feature

mini-git> commit "Fix login bug"
[feature m4n5o6] Fix login bug

mini-git> switch main
Switched to branch: main

mini-git> merge feature
[main p7q8r9] Merge branch 'feature' into main
Parents: j1k2l3 m4n5o6

mini-git> log
commit a1b2c3 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00) [feature]
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00) [main]
Add payment feature
commit j1k2l3 (Bob, 2024-01-15 09:45:00) [main]
Add payment tests
commit m4n5o6 (Alice, 2024-01-15 10:00:00) [feature]
Fix login bug
commit p7q8r9 (Alice, 2024-01-15 10:15:00) [main]
Merge: j1k2l3 m4n5o6
Merge branch 'feature' into main

mini-git> ancestors p7q8r9
Ancestors of p7q8r9: 5 commits

- j1k2l3: Add payment tests
- m4n5o6: Fix login bug
- g7h8i9: Add payment feature
- d4e5f6: Add login feature
- a1b2c3: Initial commit

mini-git> path d4e5f6 g7h8i9
Path: d4e5f6 -> a1b2c3 -> g7h8i9

mini-git> path a1b2c3 p7q8r9
Path: a1b2c3 -> d4e5f6 -> m4n5o6 -> p7q8r9

mini-git> search login
Found 2 commits:

- d4e5f6: Add login feature
- m4n5o6: Fix login bug

mini-git> search "LOGIN bug"
Found 1 commit:

- m4n5o6: Fix login bug

mini-git> search --author=bob
Found 1 commit:

- j1k2l3: Add payment tests

mini-git> log --sort-by=date
commit a1b2c3 (Alice, 2024-01-15 09:00:00)
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00)
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00)
Add payment feature
commit j1k2l3 (Bob, 2024-01-15 09:45:00)
Add payment tests
commit m4n5o6 (Alice, 2024-01-15 10:00:00)
Fix login bug
commit p7q8r9 (Alice, 2024-01-15 10:15:00)
Merge: j1k2l3 m4n5o6
Merge branch 'feature' into main

mini-git> log --sort-by=author
commit a1b2c3 (Alice, 2024-01-15 09:00:00)
Initial commit
commit d4e5f6 (Alice, 2024-01-15 09:15:00)
Add login feature
commit g7h8i9 (Alice, 2024-01-15 09:30:00)
Add payment feature
commit m4n5o6 (Alice, 2024-01-15 10:00:00)
Fix login bug
commit p7q8r9 (Alice, 2024-01-15 10:15:00)
Merge: j1k2l3 m4n5o6
Merge branch 'feature' into main
commit j1k2l3 (Bob, 2024-01-15 09:45:00)
Add payment tests

mini-git> SWITCH dev
Unknown branch: dev

mini-git> ancestors zzz999
Unknown commit: zzz999

mini-git> commit "oops
Invalid args

mini-git> log --sort-by=size
Invalid args

mini-git> hello
Unknown command: hello (type HELP)

mini-git> exit
Bye.
```

</details>

따라 하기 9~11단계가 끝났을 때의 커밋 그래프다(`main` 에서 `feature` 를 합친 모양).

```mermaid
gitGraph
    commit id: "a1b2c3"
    branch feature
    commit id: "d4e5f6"
    checkout main
    commit id: "g7h8i9"
    commit id: "j1k2l3 (Bob)"
    checkout feature
    commit id: "m4n5o6"
    checkout main
    merge feature id: "p7q8r9"
```

---

## 1. CLI 공통 규칙
> 🧒 명령은 대문자로 쳐도 소문자로 쳐도 같고, 띄어쓰기가 있는 글은 따옴표로 묶는다. 틀리면 꺼지지 않고 정해진 한 줄로 알려 준다.

| 규칙 | 구현 위치 | 실행 증거 |
|---|---|---|
| 명령어 대소문자 무시 | `minigit/cli.py` `Shell.execute` — 첫 단어를 `lower()` 해서 명령 표에서 찾는다 | `SWITCH dev` → `Unknown branch: dev`(13단계) · 테스트 `test_commands_case_insensitive` |
| 공백 포함 인자는 따옴표 | `split_line()` = 표준 `shlex.split` (큰따옴표·작은따옴표 모두) | `commit "Add login feature"` · `search --author="alice kim"` |
| 옵션 형식 통일 | `--author=<name>`, `--sort-by=date\|author` 만 받는다. `--sort-by date`(띄어 씀)는 `Invalid args` | 테스트 `test_standard_errors` |
| 표준 에러 문구 | `Invalid args` · `Unknown branch: <name>` · `Unknown commit: <hash>` 를 `MiniGitError` 로 올려 그대로 출력 | 13단계 화면 |

에러 문구 전체 목록(전부 `tests/test_cli.py` 의 `test_standard_errors` 가 확인한다):

| 입력 | 출력 |
|---|---|
| 인자 수가 틀림(`branch`, `branch a b`, `path a1b2c3`, `commit`, `exit now`, `help me`) · 빈 메시지(`commit ""`) · 따옴표 짝 안 맞음 · 모르는 옵션(`search --title=x`, `log extra`) · 없는 정렬 기준(`--sort-by=size`) | `Invalid args` |
| 없는 브랜치로 `SWITCH`/`MERGE` | `Unknown branch: <name>` |
| 없는 hash 로 `PATH`/`ANCESTORS` (PATH 는 첫 번째부터 확인) | `Unknown commit: <hash>` |
| 이미 있는 브랜치를 또 만들기 | `Branch already exists: <name>` |
| `INIT` 전에 다른 명령 | `Not a repository. Run INIT <user_name> first.` |
| 없는 명령 | `Unknown command: <word> (type HELP)` |

## 2. 커밋 그래프
> 🧒 커밋 하나 = 사진 한 장 + 「바로 앞 사진 번호」 메모. 메모를 따라가면 과거로만 가니까 빙글빙글 도는 길(사이클)이 생길 수 없다.

- **노드** — `minigit/models.py` 의 `Commit`(`frozen` 데이터클래스): 과제 최소 필드 `hash`, `message`, `author`, `timestamp`, `parents` 에
  `branch`(만들 때 HEAD 가 있던 브랜치 — LOG 의 `[main]` 표시)와 `seq`(만든 순서 — 위상 정렬 동률 기준)를 더했다.
- **부모 0개 이상** — `parents` 는 튜플이다. 첫 커밋 `()`, 보통 커밋 `(HEAD,)`, merge 커밋 `(ours, theirs)`.
- **DAG 보장** — `CommitGraph.add()` 는 **이미 있는** 커밋만 부모로 받는다(없으면 거부). 새 커밋은 과거만 가리키므로 사이클이 생길 수 없다.
  위상 정렬이 커밋을 다 내보내지 못하면 사이클로 보고 예외를 내는 안전장치도 있다.
- **hash 로 빠른 조회** — `CommitGraph._commits: dict[str, Commit]`(해시맵). `get()` 은 평균 O(1). 거꾸로 따라가기 위한 `_children`(부모 → 자식 목록)도 같이 둔다.
- **hash 유일성 보장** — `minigit/hashing.py`. 두 생성기 모두 후보를 만든 뒤 해시맵에 **이미 있는지 물어보고**, 있으면 다른 후보를 만든다.

| 생성기 | 언제 | 모양 | 겹침 처리 |
|---|---|---|---|
| `ContentHasher` | 기본 | SHA-1(카운터 + 작성자·시각·메시지·부모) 앞 7글자, 예 `d9ab07f` | Git 처럼 같은 요약을 한 글자씩 더 길게 자른다(테스트: 길이 1 로 줄여 후보 16개를 다 써도 40개 모두 다름) |
| `DemoHasher` | `--demo` | `a1b2c3` → `d4e5f6` → `g7h8i9` → `j1k2l3` … (글자 a–z · 숫자 1–9 를 3쌍씩) | 78개마다 패턴이 돌기 때문에 바퀴 번호를 붙인다(`a1b2c31`). 테스트가 1000개 연속 유일을 확인 |

```mermaid
flowchart LR
    U["mini-git&gt; 한 줄"] --> P["cli.split_line<br/>(shlex, 따옴표)"] --> S["cli.Shell<br/>명령 표 → 처리 함수"]
    S --> R["repository.Repository<br/>브랜치 · HEAD · 사용자"]
    R --> G["graph.CommitGraph<br/>해시맵 + 자식 목록"]
    R --> I["index.CommitIndexes<br/>키워드 · 작성자 역색인"]
    R --> O["sorting.merge_sort<br/>LOG --sort-by"]
    G --> H["pqueue.MinHeap<br/>Kahn 후보"]
    R --> X["hashing · clock<br/>유일 hash · 시각"]
```

## 3. 역색인
> 🧒 책 맨 뒤 「찾아보기」처럼, 커밋을 만들 때 미리 `단어 → 커밋 번호들` 을 적어 둔다. 찾을 때는 그 쪽만 펼치면 된다.

- 구현: `minigit/index.py` — `InvertedIndex`(키 → hash 목록), `CommitIndexes`(인덱스 2종 `keywords`, `authors`).
- **키워드 추출** — 과제 최소 기준대로 메시지를 `split()` 하고 `lower()` 한다(`tokenize()`). 여기에 앞뒤 문장부호 떼기를 더했다(`"bug,"` → `bug`).
  색인할 때와 검색할 때 **같은 함수**를 쓰므로 어긋나지 않는다. 가운데 점은 남긴다(`main.py`, `v1.2`).
- **갱신 시점** — `Repository._make_commit()` 이 커밋을 그래프에 넣은 직후 `indexes.add_commit()` 을 부른다(COMMIT·MERGE 모두).
- **순회하지 않는다** — `SEARCH` 는 `dict.get(키)` 한 번으로 후보 목록을 받는다. 커밋 목록을 훑는 코드가 검색 경로에 없다.
- 여러 단어 검색은 **AND**: 가장 짧은 목록을 기준으로 나머지 목록의 집합에 있는지만 본다.
- 같은 커밋이 같은 단어를 두 번 넣어도(`fix fix`) 목록 끝만 보면 막을 수 있어 O(1) 로 중복을 없앤다.

따라 하기 세션(`examples/full_session.txt`)을 넣은 뒤 색인 속을 들여다보는 명령이다. 파이썬 한 줄로 직접 확인할 수 있다.

```bash
# 색인 내용 출력 (Windows 는 python, 따옴표 안은 한 줄)
python3 -c "from minigit.cli import Shell; from minigit.repository import Repository; sh = Shell(Repository.demo()); [sh.execute(l) for l in open('examples/full_session.txt') if l.strip() != 'exit']; ix = sh.repo.indexes; [print('keyword', k, ix.keywords.get(k)) for k in ('login', 'bug', 'payment', 'feature')]; [print('author ', k, ix.authors.get(k)) for k in ('alice', 'bob')]"
```

실제 출력 — `feature` 는 merge 메시지의 `'feature'` 에서 따옴표를 떼고 색인돼 `p7q8r9` 도 들어 있다.

```text
keyword login ['d4e5f6', 'm4n5o6']
keyword bug ['m4n5o6']
keyword payment ['g7h8i9', 'j1k2l3']
keyword feature ['d4e5f6', 'g7h8i9', 'p7q8r9']
author  alice ['a1b2c3', 'd4e5f6', 'g7h8i9', 'm4n5o6', 'p7q8r9']
author  bob ['j1k2l3']
```

## 4. 정렬 알고리즘 직접 구현
> 🧒 출석부를 이름순으로 다시 쓰는 일을 컴퓨터에 맡기지 않고, 「반으로 나눠 각각 정리한 뒤 앞에서부터 비교하며 합치기」를 직접 짰다.

- 구현: `minigit/sorting.py` — `merge_sort`(LOG 정렬에 사용), `insertion_sort`·`quick_sort`(보너스 비교용).
- **비교 기준 교체** — 세 함수 모두 `key` 함수를 받는다. LOG 는 `minigit/repository.py` 의 `SORT_KEYS` 를 쓴다.

| `--sort-by=` | 키 | 동률일 때 |
|---|---|---|
| `date` | `commit.timestamp` | 만든 순서 유지(안정 정렬) — 테스트 `test_sort_by_date_ties_keep_creation_order` 가 같은 시각 3개로 확인 |
| `author` | `commit.author.lower()`(대소문자 무시) | 만든(=시간) 순서 유지 — 12단계 화면의 Alice 5개 |

- **표준 정렬 API 미사용** — `sorted()`·`list.sort()` 뿐 아니라 정렬과 관련된 `heapq`·`bisect`, 그래프 라이브러리(`networkx`·`graphlib`)도 쓰지 않았다.
  위상 정렬의 우선순위 큐도 직접 짠 `minigit/pqueue.py` `MinHeap` 이다.
- **어떻게 확인하나** — 글자 검색(grep)은 설명 문장(「`sorted()` 를 쓰지 않는다」)이나 `log_sorted` 같은 함수 이름까지 걸린다.
  그래서 `tests/test_constraints.py` 가 파이썬 문법 트리(AST)에서 **실제 호출과 import 만** 세어 0건인지 확인한다(검사기가 금지 코드를 실제로 잡는지도 함께 시험).

```bash
# 금지 API 검사 테스트만 돌리기
python3 -m unittest tests.test_constraints -v
```

실제 출력:

```text
test_checker_catches_violations (tests.test_constraints.ConstraintTest.test_checker_catches_violations) ... ok
test_no_standard_sort_or_graph_library (tests.test_constraints.ConstraintTest.test_no_standard_sort_or_graph_library) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.022s

OK
```

- 테스트도 정답 비교에 `sorted()` 를 쓰지 않고 「앞 키 ≤ 뒤 키」와 원소 개수로만 확인한다(`tests/test_sorting.py`).

## 5. 명령어 기능
> 🧒 명령마다 「무엇을 하나 → 어느 함수가 하나 → 실제로 뭐가 나왔나」를 한 줄씩 적었다.

| 명령 | 하는 일 | 구현 | 실행 증거(따라 하기) |
|---|---|---|---|
| `INIT <user_name>` | 저장소 생성, `main` 브랜치 + HEAD, 현재 사용자 설정. 다시 치면 기록은 두고 사용자만 바꿈 | `Repository.init` | 4·9단계 |
| `BRANCH <branch_name>` | 현재 HEAD 커밋을 가리키는 새 브랜치 | `Repository.create_branch` | 5단계 |
| `SWITCH <branch_name>` | HEAD 를 그 브랜치로 | `Repository.switch` | 5단계 |
| `COMMIT <message>` | HEAD 를 부모로 새 커밋, 브랜치 전진, 역색인 2종 갱신 | `Repository.commit` → `_make_commit` | 4·5단계 |
| `LOG` | 모든 커밋, **부모가 자식보다 먼저**(Kahn 위상 정렬, 동률은 만든 순서) | `CommitGraph.topological_order` | 6·10단계 |
| `LOG --sort-by=date\|author` | 병합 정렬(안정)로 시각·작성자순 | `Repository.log_sorted` → `merge_sort` | 8·12단계 |
| `PATH <c1> <c2>` | 간선을 무방향으로 본 최단 경로(BFS), 동률이면 `h1->h2->…` 사전순 최소, 없으면 `No path` | `CommitGraph.shortest_path` | 7·11·14단계 |
| `ANCESTORS <hash>` | 부모를 따라 닿는 모든 조상(BFS, 중복 없이, 가까운 순) | `CommitGraph.ancestors` | 10단계 |
| `SEARCH <keyword>` | 키워드 역색인(여러 단어는 AND) | `CommitIndexes.search_keyword` | 7·12단계 |
| `SEARCH --author=<name>` | 작성자 역색인(대소문자 무시) | `CommitIndexes.search_author` | 12단계 |
| `exit` / `quit` | REPL 종료(Ctrl+D·Ctrl+C 도 조용히 종료) | `run_repl` | 13단계 |

**이웃을 「부모만」으로 좁히면 무엇이 달라지는가** — `PATH` 는 과제 정의대로 간선을 **무방향**으로 본다. 그래서 `_neighbors` 가 부모와 자식을 모두 돌려준다.
만약 부모 방향으로만 움직일 수 있다면 탐색은 「조상으로 가는 길」만 찾는다. [scripts/parent_only_path.py](scripts/parent_only_path.py) 가 같은 그래프에서 둘을 돌려 비교한다
(원문 결과 = [examples/parent_only_path.txt](examples/parent_only_path.txt)).

| 물음 | 부모 + 자식(지금의 `PATH`) | 부모만 허용 |
|---|---|---|
| `d → e` (갈라진 다른 가지) | `d->f->e` | `No path` |
| `e → d` | `e->f->d` | `No path` |
| `f → a` (merge 커밋에서 뿌리로) | `f->d->b->a` | `f->d->b->a` (같다) |
| `a → f` (뿌리에서 최신으로) | `a->b->d->f` | `No path` |

구현을 부모 전용으로 바꾸려면 두 군데를 고친다. ① **탐색 시작점** — 부모 방향은 거슬러만 가므로 `source` 에서 BFS 를 시작한다(지금은 `target` 에서 거리를 구한다).
② **이웃 정의** — `_neighbors` 가 `self._children[...]` 을 더하지 않고 부모만 돌려준다. 그러면 `ANCESTORS` 와 같은 탐색이 되고, 위 표처럼 가지 사이나 자손 방향의 길은 모두 없다.

**PATH 동률 규칙을 어떻게 지키나** — `target` 에서 BFS 로 모든 커밋까지 거리를 구한 뒤, `source` 에서 출발해 매 걸음
「`target` 에 한 칸 가까운 이웃 중 hash 가 사전순 최소」를 고른다. 최단 경로들은 hash 개수가 같고 구분자 `-` 가
hash 글자(0-9, a-z)보다 작아서, 이 탐욕 선택이 「`->` 로 이은 문자열의 사전순 최소」와 같다.
`tests/test_graph.py` 가 무작위 DAG 60개 × 10쌍에서 **모든 최단 경로를 전수로 모아 문자열로 비교한 정답**과 맞는지 확인한다(길이가 다른 hash, 접두어 관계 포함).

```mermaid
flowchart TD
    A["PATH s t"] --> B{"s, t 가 해시맵에 있나?"}
    B -- "없음" --> E["Unknown commit: …"]
    B -- "있음" --> C["t 에서 BFS<br/>이웃 = 부모 + 자식"]
    C --> D{"s 에 닿았나?"}
    D -- "아니오" --> N["No path"]
    D -- "예" --> F["s 에서 한 걸음씩:<br/>거리 1 작은 이웃 중<br/>hash 사전순 최소"]
    F --> G["Path: s -> … -> t"]
```

**과제 결과 예시와 대조** — `tests/test_cli.py` 의 `test_main_py_reproduces_example_exactly` 가 과제 「8. 결과 예시」를
글자 그대로 옮겨 두고, `python main.py --demo` 에 같은 명령을 넣은 출력과 **완전히 같은지** 비교한다(통과).

## 🎁 보너스
> 🧒 과제가 「해 보면 좋다」고 한 세 가지를 다 했다.

### 보너스 1. DIFF — 두 텍스트 파일 줄 단위 비교
`minigit/diff.py` 의 `diff_lines()` 가 최장 공통 부분 수열(LCS)을 동적 계획법 O(n×m) 으로 구해, 공통(`  `)·삭제(`- `)·추가(`+ `)를 나눈다.
저장소 없이도 쓸 수 있다(파일 내용 **추적**은 하지 않는다 — 과제 범위 제약). 표가 400만 칸을 넘는 큰 파일은 메모리를 지키려고 거절한다. 실제 출력:

```text
mini-git> diff examples/old.txt examples/new.txt
--- examples/old.txt
+++ examples/new.txt
  apple
- banana
+ blueberry
  cherry
  date
+ elderberry
2 added, 1 removed, 3 common
```

### 보너스 2. MERGE — 부모가 2개인 merge 커밋
`Repository.merge()`: 현재 HEAD 와 대상 브랜치 HEAD 를 부모로 하는 커밋을 만든다(9단계 `p7q8r9`). 대상이 이미 조상이면 `Already up to date.`,
현재 브랜치에 커밋이 없으면 fast-forward(대상 커밋으로 옮기기만), 자기 자신은 `Cannot merge a branch into itself: <name>`.
merge 덕분에 PATH 동률 규칙이 실제로 갈리는 다이아몬드가 생긴다(11단계).

### 보너스 4. 규모가 커지면 어디가 병목인가

[scripts/scale_bench.py](scripts/scale_bench.py) 가 커밋 수를 늘리며 세 연산과 메모리를 잰다
(원문 결과 = [examples/scale_bench.txt](examples/scale_bench.txt)). 그래프는 main 가지에 20개마다 side 가지가 갈라졌다 merge 되는 모양이다.

| 커밋 수 | LOG(위상 정렬) | PATH(무방향 BFS) | ANCESTORS | 메모리 |
|---|---|---|---|---|
| 1,000 | 0.4 ms | 0.4 ms | 0.1 ms | 0.5 MB |
| 10,000 | 4.6 ms | 3.5 ms | 1.8 ms | 4.9 MB |
| 40,000 | 23.7 ms | 22.7 ms | 10.1 ms | 20.2 MB |

**읽는 법** — 커밋 수가 40배 늘면 시간도 약 50~60배, 메모리도 40배 늘었다. 세 연산이 모두 그래프를 한 번 훑는 O(V+E) 라서 **선형**으로 늘어난다.

**큰 규모에서 예상되는 병목과 개선** — 위 비율을 그대로 적으면 1,000,000 커밋은 LOG 약 0.6초, 메모리 약 500MB 다(40,000 기준의 25배. 측정이 아니라 계산이다).

| 병목 지점 | 왜 | 개선 |
|---|---|---|
| **메모리** — 커밋 전부를 `dict` 에 올려 둔다 | 세 연산 모두 시작 전에 그래프 전체가 메모리에 있어야 한다 | 커밋 본문은 디스크에 두고 그래프에는 hash·부모만 남긴다. 1,000,000 커밋의 부모 정보는 수십 MB 다 |
| **그래프 구성** — `INIT` 때 커밋을 전부 다시 읽어 `add` 한다 | 저장소를 열 때마다 O(V) 다 | hash → 부모 목록을 파일에 미리 써 두고(외부 인덱스) 열 때는 그것만 읽는다 |
| **검색(`SEARCH`)** — 역색인이 메모리에 있다 | 단어가 늘면 색인이 커밋 수보다 빨리 커진다 | 색인을 디스크에 두고(예: SQLite) 필요한 단어만 읽는다. 색인 갱신은 커밋 때 즉시 하지 말고 몇 개 모아서 한다(지연 색인) |
| **역색인 갱신** — `COMMIT` 때마다 메시지의 단어를 색인에 더한다 | 커밋 한 번의 비용은 메시지의 단어 수에 비례한다. 병목은 커밋 수가 아니라 **색인을 메모리에 두는 것** 이다 | 위 검색 행과 같다. 색인을 디스크로 옮기고(`SEARCH` 는 그때만 읽는다) 변경분은 모아서 한 번에 쓴다 |

위상 정렬은 이미 최소 힙(`minigit.pqueue.MinHeap`)으로 후보를 뽑아 O((V+E) log V) 다. 측정에서도 다른 두 연산과 같은 비율로 늘어났으므로 지금은 병목이 아니다.

### 보너스 3. 정렬 알고리즘 성능 비교
`python3 main.py --bench` 가 같은 입력(고정 시드 난수, 이미 정렬된 수열)을 세 알고리즘에 넣고 한 칸에 3번 재서 가장 빠른 값을 찍는다. 실제 출력(ms):

```text
input        n       merge (ms)       quick (ms)   insertion (ms)
-----------------------------------------------------------------
random     100             0.08             0.05             0.10
random     500             0.50             0.31             2.90
random    1000             1.06             0.71            13.08
random    2000             2.38             1.55            58.08
random    4000             5.25             3.51           232.92
sorted     100             0.06             0.03             0.01
sorted     500             0.37             0.18             0.05
sorted    1000             0.80             0.40             0.11
sorted    2000             1.66             0.90             0.23
sorted    4000             3.54             1.92             0.49
```

1. **무작위 입력**: n 을 2배로 늘리면 삽입 정렬은 약 4배(13.08 → 58.08 → 232.92)로 늘어난다 — O(n²). 병합·퀵은 약 2.2~2.3배 — O(n log n).
2. n = 4000 에서 삽입 정렬은 병합 정렬보다 **약 44배**(232.92 ÷ 5.25) 느리다.
3. **이미 정렬된 입력**: 삽입 정렬이 가장 빠르다(4000개 0.49 ms). 안쪽 반복이 한 번도 돌지 않는 최선 경우 O(n) 이라서다.
4. 퀵 정렬이 병합 정렬보다 약 1.5배 빠르지만 **불안정**하다(`tests/test_sorting.py` 의 `test_quick_sort_is_not_stable_here` 가 실제로 순서가 깨지는 입력을 보여 준다).
   LOG 는 「같은 작성자의 커밋은 시간 순서 유지」가 필요해서 병합 정렬을 쓴다.
5. 측정값은 실행할 때마다 ±10% 정도 흔들린다. 그래서 절대값보다 배율로 읽었다.

## 📝 설명
> 🧒 과제 「3. 과제 목표」의 다섯 문장에, 이 코드의 실제 예를 붙여 답한다.

| 과제 목표 | 설명(이 코드의 예) |
|---|---|
| 커밋 그래프를 구현하고, Git 의 커밋 구조가 왜 DAG 인지 | 커밋은 부모 hash 를 기억하고, 만들 때 **이미 있는** 커밋만 부모로 삼는다. 화살표(자식 → 부모)는 항상 과거로만 향하니 출발점으로 돌아오는 길(사이클)이 없다(**비순환**). 화살표에 방향이 있고(**방향성**), merge 커밋 `p7q8r9` 처럼 부모가 둘일 수 있어 나무(트리)가 아니라 **그래프**다. 커밋은 만든 뒤 바뀌지 않으므로(`frozen`) 나중에 사이클을 끼워 넣을 수도 없다. |
| 「부모가 먼저 출력되는 로그」에 필요한 접근 | 시각 순서는 부모-자식 관계를 보장하지 않는다(다른 컴퓨터의 시계가 틀릴 수 있고, 같은 초에 여러 개가 생긴다). 그래서 **위상 정렬**을 쓴다: 부모 수(진입 차수)가 0 인 커밋부터 내보내고, 내보낼 때마다 자식의 남은 부모 수를 줄여 0 이 되면 후보로 넣는다(Kahn). 후보가 여럿이면 만든 순서가 빠른 것 — 직접 짠 최소 힙. O((V+E) log V). 10단계에서 merge 커밋 `p7q8r9` 는 두 부모 `j1k2l3`·`m4n5o6` 뒤에 나왔다. |
| 두 커밋 사이 최단 경로와 모든 조상 탐색 | **최단 경로**: 간선 하나의 비용이 모두 1 이므로 BFS 가 처음 닿을 때가 최단이다. 간선을 무방향으로 보므로 이웃 = 부모 + 자식. 동률은 거리표를 이용한 사전순 탐욕 선택(5절). O(V+E). **조상**: 부모만 따라 BFS 하며 `visited` 집합으로 두 번 넣지 않는다 — `a1b2c3` 는 두 길로 닿지만 한 번만 나온다. O(V+E). |
| 정렬 알고리즘을 직접 구현하고 평균/최악 시간복잡도·안정성 | 아래 표. LOG 는 병합 정렬: 최악도 O(n log n) 이고 **안정**(같은 키면 왼쪽 먼저 꺼내는 `<=`)이라 작성자순에서도 시간 순서가 유지된다. |
| 역색인의 동작 원리와 순회보다 빠른 이유 | 커밋할 때 `단어 → hash 목록` 을 미리 적어 둔다. 순회 검색은 커밋 N 개의 메시지(평균 길이 L)를 다 훑어 **O(N·L)**, 역색인은 해시맵 조회 평균 **O(1)** + 결과 k 개 출력 **O(k)**. 커밋이 100만 개여도 `login` 이 든 커밋이 2개면 2개만 본다. 대신 커밋할 때 토큰 수만큼 색인을 갱신하는 비용과 메모리를 미리 낸다. |

| 정렬 | 최선 | 평균 | 최악 | 안정 | 이 코드에서 |
|---|---|---|---|---|---|
| 병합 정렬 `merge_sort` | O(n log n) | O(n log n) | O(n log n) | ✅ | LOG `--sort-by` |
| 삽입 정렬 `insertion_sort` | O(n) | O(n²) | O(n²) | ✅ | 벤치마크 |
| 퀵 정렬 `quick_sort` | O(n log n) | O(n log n) | O(n²) | ❌ | 벤치마크 |

## 🔍 이렇게 해석했다
> 🧒 과제 글이 정하지 않은 부분은 아래처럼 정하고 테스트로 고정했다.

1. **LOG 는 모든 커밋**을 보여 준다(HEAD 에서 닿는 것만이 아니라). 과제 예시에서 `main` 에 있을 때도 `feature` 커밋 `d4e5f6` 이 나오기 때문이다.
2. **`[main]` 표시는 그 커밋을 만든 브랜치**다(브랜치 끝 표시가 아니다). 예시에서 `main` 의 끝은 `g7h8i9` 인데 `a1b2c3` 에도 `[main]` 이 붙어 있기 때문이다. `LOG --sort-by` 는 예시대로 표시를 빼고 찍는다.
3. **다시 `INIT` 하면 사용자만 바꾼다**(Git 의 「Reinitialized existing repository」). 사용자를 정하는 명령이 `INIT` 하나뿐이라, 작성자 검색·정렬을 보여 주려면 기록을 지우지 않고 작성자를 바꿀 길이 필요했다.
4. **첫 커밋 전 `BRANCH` 는 빈 브랜치**를 만든다. 그 브랜치의 첫 커밋은 부모가 없는 새 뿌리가 된다(Git 의 `switch --orphan` 과 비슷). 이렇게 해야 `No path` 가 실제로 나올 수 있다(14단계).
5. **SEARCH 키워드는 단어 단위로 정확히 일치**한다(`login` 은 `logins` 를 찾지 않는다 — 찾아보기와 같다). 여러 단어는 AND, 대소문자 무시, 앞뒤 문장부호 무시.
6. **문자열 인자는 따옴표가 없으면 남은 단어를 이어 붙인다**(`commit Add login` = `commit "Add login"`). 브랜치 이름·hash 처럼 한 단어여야 하는 인자는 개수가 틀리면 `Invalid args`.
7. **hash 입력은 대소문자를 무시**한다(`path d4e5f6 G7H8I9` 도 된다). 앞 몇 글자만 치는 축약은 받지 않는다 — 해시맵 O(1) 조회를 지키려고.
8. **`ANCESTORS` 는 자기 자신을 빼고** 가까운 순(BFS)으로 찍는다.
9. hash 는 기본이 SHA-1 앞 7글자, `--demo` 가 예시 모양(`a1b2c3`)이다. 과제가 「구현 방식 자유, 단 중복 금지」라 둘 다 해시맵 확인으로 유일성을 보장한다.

## 🔎 코드 리뷰로 고친 것
> 🧒 다른 눈(AI 코드 리뷰 도구 OCR)에게 코드를 보여 주고, 지적마다 **먼저 실패하는 테스트로 재현한 뒤** 맞는 것만 고쳤다.

1차 리뷰(핵심 기능 커밋까지, 12개 파일) — 지적 6건, 6건 모두 재현돼 반영(`tests/test_review_fixes.py`).

| 지적 | 재현 | 고친 뒤 |
|---|---|---|
| 병합 정렬이 `<=` 로 비교 — `<` 만 정의한 키에서 `TypeError` | `merge_sort(data, key=OnlyLessThan)` 오류 | 세 정렬 모두 `<` 하나로만 비교(안정성은 그대로) |
| `key or _identity` — 거짓으로 평가되는 키 함수를 무시 | `__bool__` 이 False 인 키가 무시됨 | `key is None` 으로 명시 판정 |
| `ContentHasher(length=0)` 두 번째 hash 에서 무한 루프 | 1초 안에 안 끝남 | 0 이하 길이는 `ValueError` |
| 없는 커밋끼리 `is_ancestor("x", "x")` 가 참 | `True` 반환 | `Unknown commit` |
| `exit now` 가 인자를 버리고 종료 | 종료됨 | `Invalid args` |
| `help me` 가 인자를 버리고 도움말 | 도움말 출력 | `Invalid args` |

같은 자리를 보다가 하나 더 찾았다: 짧은 hash 후보(16^길이 개)를 다 쓰면 끝없이 돌 수 있었다. 이제 Git 처럼 같은 요약을 한 글자씩 더 길게 자른다.

2차 리뷰(보너스·1차 수정분, 8개 파일) — 지적 4건, 3건 반영 · 1건 반려.

| 지적 | 판단 | 처리 |
|---|---|---|
| `ContentHasher(length=41)` — SHA-1 요약은 40글자라 후보가 없어 무한 루프 | 재현됨 | 1~40 밖은 `ValueError` |
| 벤치 `time_once(repeat=0)` 이 `UnboundLocalError` | 재현됨 | 0 이하는 `ValueError` |
| DIFF 의 LCS 표가 O(n×m) 메모리 — 큰 파일이면 `MemoryError` 로 REPL 이 죽음 | 상한이 없던 게 맞음 | 표가 400만 칸(약 2000줄 × 2000줄)을 넘으면 `Files too large to diff: …` 로 거절 |
| 마지막 줄 끝 줄바꿈 유무(`a` vs `a⏎`)를 구분하지 못함 | **반려** | 과제는 「줄 단위」 비교다. 줄바꿈 유무는 줄이 아니라 파일 끝 형식이라 범위 밖으로 보고, docstring 에 명시했다 |

## 📁 파일 구성
과제 필수 제출물은 `main.py`(진입점) + `README.md` 다. 알고리즘은 과제 제약(「탐색/정렬/인덱싱은 독립된 함수 또는 클래스」)대로 모듈을 나눴다.

```text
.
├── main.py                  # 진입점: python main.py [--demo] [--bench]
├── minigit/
│   ├── models.py            # Commit 노드, MiniGitError
│   ├── hashing.py           # 유일 hash 생성기 2종 (ContentHasher, DemoHasher)
│   ├── clock.py             # SystemClock, FakeClock(--demo)
│   ├── graph.py             # CommitGraph: 해시맵 · Kahn 위상 정렬 · 조상 BFS · 최단 경로
│   ├── pqueue.py            # MinHeap (heapq 대신 직접 구현)
│   ├── index.py             # InvertedIndex, CommitIndexes (키워드 · 작성자)
│   ├── sorting.py           # merge_sort, insertion_sort, quick_sort
│   ├── repository.py        # Repository: INIT · BRANCH · SWITCH · COMMIT · MERGE …
│   ├── cli.py               # 파싱 · 명령 표 · 출력 형식 · REPL
│   ├── diff.py              # (보너스) LCS 줄 비교
│   └── bench.py             # (보너스) 정렬 벤치마크
├── examples/                # 따라 하기 명령 파일 · diff 예제 파일
└── tests/                   # unittest 88개
```

## 📖 용어 사전
쉬운 말 순서로 적었다. 모르는 말이 나오면 여기서 찾는다.

- **터미널**: 마우스 대신 글자로 컴퓨터에 일을 시키는 창. 명령을 치고 Enter 를 누르면 실행된다.
- **프롬프트(`mini-git>`)**: 「명령을 기다리는 중」 표시. 그 뒤에 명령을 친다.
- **REPL**: 읽고(Read) → 실행하고(Eval) → 결과를 찍고(Print) → 다시(Loop). `exit` 까지 반복하는 대화형 화면.
- **Git**: 파일이 언제 어떻게 바뀌었는지 기록해 두는 도구. 이 프로그램은 그 뼈대(커밋 기록)만 흉내 낸다.
- **저장소(repository)**: 기록을 담는 앨범 한 권. `INIT` 으로 편다.
- **커밋(commit)**: 앨범에 붙인 사진 한 장. 메시지·작성자·시각·부모를 가진다.
- **hash**: 커밋마다 붙는 고유 번호(`a1b2c3`). 같은 번호가 두 번 나오지 않는다.
- **부모 / 자식**: 이 커밋 바로 앞(부모)과 바로 뒤(자식) 커밋. 화살표는 자식 → 부모.
- **브랜치(branch)**: 가계도의 가지. 「이 가지의 마지막 커밋」을 가리키는 이름표.
- **HEAD**: 「지금 내가 서 있는 가지」. 새 커밋은 HEAD 가 가리키는 커밋 뒤에 붙는다.
- **merge(병합)**: 두 가지를 하나로 합치기. 부모가 둘인 커밋이 생긴다.
- **그래프 / 노드 / 간선**: 점(노드 = 커밋)과 선(간선 = 부모 관계)으로 된 그림.
- **DAG(방향성 비순환 그래프)**: 선에 방향이 있고, 따라가도 제자리로 돌아오는 길이 없는 그래프.
- **조상**: 부모, 부모의 부모, … 를 끝까지 따라가며 닿는 모든 커밋.
- **위상 정렬**: 「부모가 항상 자식보다 먼저」가 되게 줄 세우기. 옷 입는 순서(속옷 → 바지 → 신발)를 정하는 것과 같다.
- **BFS(너비 우선 탐색)**: 가까운 곳부터 한 겹씩 넓혀 가며 찾기. 지하철에서 한 정거장 거리 역들, 두 정거장 거리 역들 순서로 보는 것.
- **최단 경로**: 간선(정거장)을 가장 적게 지나는 길.
- **사전순**: 국어사전에 실리는 순서. `d4e5f6` 가 `g7h8i9` 보다 앞이다.
- **역색인(inverted index)**: 책 뒤 「찾아보기」. 단어 → 그 단어가 나온 커밋 목록.
- **해시맵(dict)**: 이름표로 물건을 바로 꺼내는 사물함. 몇 개가 들어 있든 거의 한 번에 찾는다.
- **정렬 / 안정 정렬**: 기준대로 줄 세우기. 안정 정렬은 기준이 같은 것끼리 원래 순서를 지킨다.
- **시간복잡도(O 표기)**: 데이터가 늘 때 일이 얼마나 빨리 늘어나는지. O(n²) 는 2배 → 4배, O(n log n) 은 2배 → 2배 조금 넘게.
- **LCS(최장 공통 부분 수열)**: 두 글에서 순서를 지키며 공통으로 남는 가장 긴 줄 묶음. DIFF 가 쓴다.
- **unittest**: 파이썬에 들어 있는 자동 테스트 도구. `python3 -m unittest` 로 돌린다.
- **`--demo`**: 예시와 같은 hash·시각을 내는 재현 모드. 실제 사용은 옵션 없이 켠다.
