// Step 2.3 Domain Service + Step 2.8 Specification

package library

// --- Step 2.3 Domain Service ---

// OverdueFineCalculator は延滞料金の計算ロジック。
// 料金単価をどう決めるかの余地を残すため Loan 内ではなく外に出している。
// Stateless。
type OverdueFineCalculator struct {
	finePerDay Money
}

func NewOverdueFineCalculator(finePerDay Money) *OverdueFineCalculator {
	return &OverdueFineCalculator{finePerDay: finePerDay}
}

func DefaultOverdueFineCalculator() *OverdueFineCalculator {
	return &OverdueFineCalculator{finePerDay: NewMoneyOrPanic(100)}
}

func (c *OverdueFineCalculator) FinePerDay() Money {
	return c.finePerDay
}

// --- Step 2.8 Specification ---

// Specification[T] は仕様 (条件) を値として表現する interface。
// Go 1.18+ のジェネリクスで Python の Protocol[T] と同等の表現が可能。
type Specification[T any] interface {
	IsSatisfiedBy(candidate T) bool
}

// MemberBookPair は CanBorrowSpec の対象。Go には tuple がないので struct で表現。
type MemberBookPair struct {
	Member *Member
	Book   *Book
}

// CanBorrowSpec は会員+本のペアが「貸出可能」かを判定する Specification。
type CanBorrowSpec struct{}

func (CanBorrowSpec) IsSatisfiedBy(p MemberBookPair) bool {
	return p.Member.CanBorrow() && p.Book.IsAvailable()
}

// AndSpec は 2 つの Specification を AND で合成する。
type AndSpec[T any] struct {
	Left  Specification[T]
	Right Specification[T]
}

func (s AndSpec[T]) IsSatisfiedBy(c T) bool {
	return s.Left.IsSatisfiedBy(c) && s.Right.IsSatisfiedBy(c)
}

// OrSpec は 2 つの Specification を OR で合成する。
type OrSpec[T any] struct {
	Left  Specification[T]
	Right Specification[T]
}

func (s OrSpec[T]) IsSatisfiedBy(c T) bool {
	return s.Left.IsSatisfiedBy(c) || s.Right.IsSatisfiedBy(c)
}

// NotSpec は Specification を否定する。
type NotSpec[T any] struct {
	Inner Specification[T]
}

func (s NotSpec[T]) IsSatisfiedBy(c T) bool {
	return !s.Inner.IsSatisfiedBy(c)
}
