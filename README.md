# gpt-harness

Claude Code 웹 세션에서 ChatGPT 구독으로 GPT 워커(Daybreak Blue, ASTRA)를 부르는 플러그인 마켓플레이스입니다. 로컬에서는 ClaudeRipple 라우터가 `Agent(gpt-worker)`를 GPT로 보내지만, 웹 컨테이너에는 라우터가 없어 이 플러그인의 `gpt-agent`와 `gpt-relay` 명령을 씁니다.

프록시(`plugins/gpt-harness/bin/gpt-proxy.mjs`)는 [gpt-build-harness](https://github.com/115dkk/gpt-build-harness) v0.5.5의 것을 가져와 웹용으로 고쳤습니다. 토큰은 환경 변수나 `~/.codex/auth.json`에서 읽고, 둘 다 없으면 헤더를 비워 웹 환경의 네트워크 비밀값이 붙이게 합니다.

## 설치

claude.ai에서 이 저장소를 플러그인 마켓플레이스로 추가하고 `gpt-harness`를 켭니다. 직접 설치하려면 이렇게 합니다.

```sh
claude plugin marketplace add 115dkk/gpt-harness
claude plugin install gpt-harness@115dkk-gpt --scope user
```

## 웹 환경 설정

- 네트워크에서 `chatgpt.com`을 허용합니다.
- 네트워크 비밀값 두 개를 `chatgpt.com`에 둡니다. `Authorization`에는 `Bearer <access_token>`, `chatgpt-account-id`에는 계정 id를 넣습니다. 값은 로컬 `~/.codex/auth.json`의 `tokens.access_token`과 `tokens.account_id`입니다.
- 액세스 토큰은 10일마다 만료되므로 그때마다 새 값으로 바꿉니다. 웹에서 갱신 토큰을 쓰지 않는 까닭은, 갱신하면 갱신 토큰이 바뀌어 로컬 Codex 로그인이 풀리기 때문입니다.
- 새 환경의 첫 세션에서 `gpt-check`로 토큰이 붙는지 확인합니다.

쓰는 법은 `plugins/gpt-harness/skills/gpt-harness/SKILL.md`에 있습니다.
