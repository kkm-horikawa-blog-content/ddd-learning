// Step 2.1 / 2.4 / 2.5 / 2.7 Loan Aggregate + Factory
//
// Loan は Aggregate Root。
// 不変条件:
//   - dueAt > borrowedAt
//   - returnedAt は borrowedAt 以降
//   - 一度返却したら状態は不変

package domain

import (
	"fmt"
	"time"
)

// LoanWindow は貸出窓 (借りた日 + 返却期限) を表す Value Object。
type LoanWindow struct {
	borrowedAt time.Time
	dueAt      time.Time
}

func NewLoanWindow(borrowedAt, dueAt time.Time) (LoanWindow, error) {
	if !dueAt.After(borrowedAt) {
		return LoanWindow{}, fmt.Errorf("due_at must be after borrowed_at")
	}
	return LoanWindow{borrowedAt: borrowedAt, dueAt: dueAt}, nil
}

func (w LoanWindow) BorrowedAt() time.Time { return w.borrowedAt }
func (w LoanWindow) DueAt() time.Time      { return w.dueAt }

// IsOverdueAt は today が期限を過ぎているか判定。同日は延滞ではない。
func (w LoanWindow) IsOverdueAt(today time.Time) bool {
	return today.After(w.dueAt)
}

// DaysOverdue は延滞日数を返す。延滞していなければ 0。
func (w LoanWindow) DaysOverdue(today time.Time) int {
	if !w.IsOverdueAt(today) {
		return 0
	}
	return int(today.Sub(w.dueAt).Hours() / 24)
}

// Loan は貸出記録 Aggregate Root。
type Loan struct {
	id            LoanID
	memberID      MemberID
	bookID        BookID
	window        LoanWindow
	returnedAt    *time.Time // nil = 未返却
	pendingEvents []DomainEvent
}

// IssueLoan は新規貸出を発行する Factory 関数 (Step 2.7)。
// LoanID 発番、貸出窓の構築 (borrowedAt + 期間) をここで責務として持つ。
// Python の Loan.issue() class method に対応。
func IssueLoan(
	memberID MemberID,
	bookID BookID,
	today time.Time,
	period LoanPeriod,
) (*Loan, error) {
	window, err := NewLoanWindow(today, today.AddDate(0, 0, period.Days()))
	if err != nil {
		return nil, err
	}
	return &Loan{
		id:       GenerateLoanID(),
		memberID: memberID,
		bookID:   bookID,
		window:   window,
	}, nil
}

// ReconstructLoan は永続化からの復元用。
func ReconstructLoan(
	id LoanID,
	memberID MemberID,
	bookID BookID,
	window LoanWindow,
	returnedAt *time.Time,
) *Loan {
	return &Loan{
		id:         id,
		memberID:   memberID,
		bookID:     bookID,
		window:     window,
		returnedAt: returnedAt,
	}
}

// --- 読み取り ---

func (l *Loan) ID() LoanID         { return l.id }
func (l *Loan) MemberID() MemberID { return l.memberID }
func (l *Loan) BookID() BookID     { return l.bookID }
func (l *Loan) Window() LoanWindow { return l.window }
func (l *Loan) ReturnedAt() *time.Time {
	if l.returnedAt == nil {
		return nil
	}
	t := *l.returnedAt
	return &t // 防御的コピー
}

func (l *Loan) IsReturned() bool { return l.returnedAt != nil }

func (l *Loan) IsOverdueAt(today time.Time) bool {
	if l.IsReturned() {
		return false
	}
	return l.window.IsOverdueAt(today)
}

// --- 同一性 ---

func (l *Loan) Equals(other *Loan) bool {
	if other == nil {
		return false
	}
	return l.id == other.id
}

// --- 振る舞い ---

// ReturnAt は返却処理。延滞料単価は引数で受け取る (料金体系の決定は Loan の責務ではない)。
func (l *Loan) ReturnAt(today time.Time, finePerDay Money) (BookReturned, error) {
	if l.IsReturned() {
		return BookReturned{}, fmt.Errorf("%w: loan %s already returned", ErrCannotReturn, l.id)
	}
	if today.Before(l.window.borrowedAt) {
		return BookReturned{}, fmt.Errorf(
			"%w: return date %s is before borrowed_at %s",
			ErrCannotReturn, today, l.window.borrowedAt,
		)
	}

	daysOver := l.window.DaysOverdue(today)
	fine, err := finePerDay.Multiply(daysOver)
	if err != nil {
		return BookReturned{}, err
	}

	l.returnedAt = &today
	event := BookReturned{
		MemberID:   l.memberID,
		BookID:     l.bookID,
		LoanID:     l.id,
		ReturnedAt: today,
		Fine:       fine,
	}
	l.pendingEvents = append(l.pendingEvents, event)
	return event, nil
}

func (l *Loan) PullEvents() []DomainEvent {
	events := l.pendingEvents
	l.pendingEvents = nil
	return events
}

// Clone は深いコピーを返す。
func (l *Loan) Clone() *Loan {
	var returnedAt *time.Time
	if l.returnedAt != nil {
		t := *l.returnedAt
		returnedAt = &t
	}
	events := make([]DomainEvent, len(l.pendingEvents))
	copy(events, l.pendingEvents)
	return &Loan{
		id:            l.id,
		memberID:      l.memberID,
		bookID:        l.bookID,
		window:        l.window,
		returnedAt:    returnedAt,
		pendingEvents: events,
	}
}
