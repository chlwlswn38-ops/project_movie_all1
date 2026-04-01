# 개발자 보안 가이드 (Developer Security Guide)

## 1. PSA: 패키지 관리자의 최신 보안 기능 안내

> [!TIP]
> **최소 릴리스 기간(Minimum Release Age) 설정 기능**
> 최신 버전의 `npm`, `bun`, `pnpm`, `uv` 패키지 관리자들은 모두 패키지의 **최소 릴리스 기간**을 설정하는 기능을 공식적으로 지원합니다.
> - 이 기능은 배포된 지 일정 기간이 지나지 않은 신규 패키지 버전을 자동으로 차단하여, 악성 패키지가 확산되기 전에 이를 방지하는 보호막 역할을 합니다.

## 2. 권장 패키지 관리자 설정

### 2.1 Lifecycle Script 비활성화
보안 분석 보고서([vulnerability_analysis.md](./vulnerability_analysis.md))에 따르면, Lifecycle Script의 비활성화는 공급망 공격을 막는 데 매우 효과적입니다.

- **글로벌 설정 (`~/.npmrc`)**:
  ```bash
  ignore-scripts=true
  ```
- **환경별 안내**:
  - `npm`: 기본적으로 스크립트를 실행하므로 위 설정이 필수적입니다.
  - `bun`, `pnpm`: 기본적으로 Lifecycle Script를 실행하지 않아 보안 측면에서 더 유리합니다.

### 2.2 패키지 버전 관리 전략
- 가능하면 안정성이 검증된 패키지 버전을 사용하십시오.
- 신규 패키지는 커뮤니티 평판과 다운로드 추이를 확인한 후 도입할 것을 권고합니다.

## 3. 보안 체크리스트
- [ ] `~/.npmrc`에 `ignore-scripts=true` 추가 여부 확인
- [ ] 사용 중인 패키지 관리자의 최신 버전 업데이트 확인 (최소 릴리스 기간 설정 기능 활용)
- [ ] 정기적으로 `npm audit` 또는 `pnpm audit` 실행
