// Step 2.2 Value Object
//
// すべて値で等価、不変。
// Go では「private field + コンストラクタ関数 + 値レシーバ」で不変性を表現する。
// 不正値を構築させないため、ゼロ値（var x Money）で生成不可にすることが重要。

package library

import (
	"crypto/rand"
	"encoding/hex"
	"fmt"
	"strings"
)

// --- ID 系 VO ---

// MemberID は会員 ID。
// value を小文字（package private）にすることで、外部から MemberID{value: "..."} を作らせない。
type MemberID struct {
	value string
}

func NewMemberID(s string) (MemberID, error) {
	if s == "" {
		return MemberID{}, fmt.Errorf("member id cannot be empty")
	}
	if !strings.HasPrefix(s, "m-") {
		return MemberID{}, fmt.Errorf("member id must start with 'm-': %s", s)
	}
	return MemberID{value: s}, nil
}

// NewMemberIDOrPanic はテスト用。production では NewMemberID を使う。
func NewMemberIDOrPanic(s string) MemberID {
	id, err := NewMemberID(s)
	if err != nil {
		panic(err)
	}
	return id
}

func GenerateMemberID() MemberID {
	return MemberID{value: "m-" + randomHex(8)}
}

func (m MemberID) String() string { return m.value }
func (m MemberID) IsZero() bool   { return m.value == "" }

// --- BookID ---

type BookID struct {
	value string
}

func NewBookID(s string) (BookID, error) {
	if s == "" {
		return BookID{}, fmt.Errorf("book id cannot be empty")
	}
	if !strings.HasPrefix(s, "b-") {
		return BookID{}, fmt.Errorf("book id must start with 'b-': %s", s)
	}
	return BookID{value: s}, nil
}

func NewBookIDOrPanic(s string) BookID {
	id, err := NewBookID(s)
	if err != nil {
		panic(err)
	}
	return id
}

func GenerateBookID() BookID {
	return BookID{value: "b-" + randomHex(8)}
}

func (b BookID) String() string { return b.value }
func (b BookID) IsZero() bool   { return b.value == "" }

// --- LoanID ---

type LoanID struct {
	value string
}

func NewLoanID(s string) (LoanID, error) {
	if s == "" {
		return LoanID{}, fmt.Errorf("loan id cannot be empty")
	}
	return LoanID{value: s}, nil
}

func GenerateLoanID() LoanID {
	return LoanID{value: "l-" + randomHex(8)}
}

func (l LoanID) String() string { return l.value }
func (l LoanID) IsZero() bool   { return l.value == "" }

// --- Money ---

// Money は金額 (円固定)。負数禁止。
type Money struct {
	yen int
}

func NewMoney(yen int) (Money, error) {
	if yen < 0 {
		return Money{}, fmt.Errorf("money cannot be negative: %d", yen)
	}
	return Money{yen: yen}, nil
}

func NewMoneyOrPanic(yen int) Money {
	m, err := NewMoney(yen)
	if err != nil {
		panic(err)
	}
	return m
}

func ZeroMoney() Money { return Money{yen: 0} }

func (m Money) Yen() int { return m.yen }

// Add は新しい Money を返す（元は変更しない、値レシーバ）。
func (m Money) Add(other Money) Money {
	return Money{yen: m.yen + other.yen}
}

// Multiply は n 倍した新しい Money を返す。
func (m Money) Multiply(n int) (Money, error) {
	if n < 0 {
		return Money{}, fmt.Errorf("cannot multiply money by negative: %d", n)
	}
	return Money{yen: m.yen * n}, nil
}

// Equals は値による等価判定。
// Go では == 演算子も struct で全フィールド比較するので使える。
// VO の場合のみ == を許容してよい（Entity は ID 比較なので Equals メソッドを書く）。
func (m Money) Equals(other Money) bool {
	return m == other
}

// --- LoanPeriod ---

type LoanPeriod struct {
	days int
}

func NewLoanPeriod(days int) (LoanPeriod, error) {
	if days <= 0 {
		return LoanPeriod{}, fmt.Errorf("loan period must be positive: %d", days)
	}
	return LoanPeriod{days: days}, nil
}

func DefaultLoanPeriod() LoanPeriod {
	return LoanPeriod{days: 14}
}

func (p LoanPeriod) Days() int { return p.days }

// --- helpers ---

func randomHex(n int) string {
	b := make([]byte, n/2+1)
	if _, err := rand.Read(b); err != nil {
		panic(err) // 暗号乱数読み取り失敗は致命的
	}
	return hex.EncodeToString(b)[:n]
}
