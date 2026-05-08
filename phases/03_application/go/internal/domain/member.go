// Step 2.1 / 2.4 / 2.5 Member Aggregate
//
// Member は Aggregate Root。
// 不変条件:
//   - len(activeLoanIDs) <= MaxActiveLoans (=3)
//   - isOverdue=true のとき新規貸出不可
//   - activeLoanIDs に重複なし

package domain

import (
	"fmt"
	"time"
)

const MaxActiveLoans = 3

// Member は会員 Aggregate Root。
// すべてのフィールドが小文字 (package private)。
// 外部からの直接書き換えはコンパイラが拒否する → Aggregate のカプセル化が型レベルで保証される。
type Member struct {
	id             MemberID
	name           string
	activeLoanIDs  map[LoanID]struct{}
	isOverdue      bool
	pendingEvents  []DomainEvent
}

// NewMember は新規会員を構築する。
func NewMember(id MemberID, name string) (*Member, error) {
	if id.IsZero() {
		return nil, fmt.Errorf("member id is required")
	}
	if name == "" {
		return nil, fmt.Errorf("member name cannot be empty")
	}
	return &Member{
		id:            id,
		name:          name,
		activeLoanIDs: map[LoanID]struct{}{},
	}, nil
}

// ReconstructMember は永続化からの復元用。Phase 4 で Repository が使う。
func ReconstructMember(
	id MemberID,
	name string,
	activeLoanIDs []LoanID,
	isOverdue bool,
) *Member {
	loans := map[LoanID]struct{}{}
	for _, l := range activeLoanIDs {
		loans[l] = struct{}{}
	}
	return &Member{
		id:            id,
		name:          name,
		activeLoanIDs: loans,
		isOverdue:     isOverdue,
	}
}

// --- 読み取り (getter のみ公開、setter は出さない) ---

func (m *Member) ID() MemberID { return m.id }
func (m *Member) Name() string { return m.name }

func (m *Member) ActiveLoansCount() int { return len(m.activeLoanIDs) }
func (m *Member) IsOverdue() bool       { return m.isOverdue }

func (m *Member) ActiveLoanIDs() []LoanID {
	out := make([]LoanID, 0, len(m.activeLoanIDs))
	for id := range m.activeLoanIDs {
		out = append(out, id)
	}
	return out
}

// --- 同一性 (Step 2.1) ---

// Equals は ID による比較。フィールドが違っても ID が同じなら同一 Entity。
func (m *Member) Equals(other *Member) bool {
	if other == nil {
		return false
	}
	return m.id == other.id
}

// --- 振る舞い (Step 2.4: 不変条件は Aggregate 内で守る) ---

// CanBorrow は単純な可否判定。Tell, Don't Ask の主張対象。
func (m *Member) CanBorrow() bool {
	return !m.isOverdue && len(m.activeLoanIDs) < MaxActiveLoans
}

// Borrow は貸出を記録する。
// Book 側の可用性は Book Aggregate 側で別途チェックされる。
func (m *Member) Borrow(
	bookID BookID,
	loanID LoanID,
	today time.Time,
	period LoanPeriod,
) (BookBorrowed, error) {
	if m.isOverdue {
		return BookBorrowed{}, fmt.Errorf("%w: member is overdue: %s", ErrCannotBorrow, m.id)
	}
	if len(m.activeLoanIDs) >= MaxActiveLoans {
		return BookBorrowed{}, fmt.Errorf(
			"%w: member has max active loans (%d): %s",
			ErrCannotBorrow, MaxActiveLoans, m.id,
		)
	}
	if _, dup := m.activeLoanIDs[loanID]; dup {
		return BookBorrowed{}, fmt.Errorf("%w: duplicate loan id: %s", ErrCannotBorrow, loanID)
	}

	dueAt := today.AddDate(0, 0, period.Days())

	m.activeLoanIDs[loanID] = struct{}{}
	event := BookBorrowed{
		MemberID:   m.id,
		BookID:     bookID,
		LoanID:     loanID,
		BorrowedAt: today,
		DueAt:      dueAt,
	}
	m.pendingEvents = append(m.pendingEvents, event)
	return event, nil
}

// RecordReturn は貸出 ID を active から外す。冪等。
func (m *Member) RecordReturn(loanID LoanID) {
	delete(m.activeLoanIDs, loanID)
}

// MarkOverdue は延滞状態にする。冪等。
// すでに延滞中なら nil event を返し pending に追加しない。
func (m *Member) MarkOverdue(today time.Time) (MemberBecameOverdue, bool) {
	if m.isOverdue {
		return MemberBecameOverdue{}, false
	}
	m.isOverdue = true
	event := MemberBecameOverdue{MemberID: m.id, OccurredAt: today}
	m.pendingEvents = append(m.pendingEvents, event)
	return event, true
}

// ResolveOverdue は延滞状態を解消する。冪等。
func (m *Member) ResolveOverdue(today time.Time) (MemberOverdueResolved, bool) {
	if !m.isOverdue {
		return MemberOverdueResolved{}, false
	}
	m.isOverdue = false
	event := MemberOverdueResolved{MemberID: m.id, OccurredAt: today}
	m.pendingEvents = append(m.pendingEvents, event)
	return event, true
}

// PullEvents は貯まったイベントを取り出す。pull すると Aggregate 内からは消える。
func (m *Member) PullEvents() []DomainEvent {
	events := m.pendingEvents
	m.pendingEvents = nil
	return events
}

// Clone は深いコピーを返す。
// In-Memory UoW のスナップショットなど、Aggregate を独立に複製したい場面で使う。
// Phase 4 で SQL repository に切り替わると不要になる。
func (m *Member) Clone() *Member {
	loans := make(map[LoanID]struct{}, len(m.activeLoanIDs))
	for id := range m.activeLoanIDs {
		loans[id] = struct{}{}
	}
	events := make([]DomainEvent, len(m.pendingEvents))
	copy(events, m.pendingEvents)
	return &Member{
		id:            m.id,
		name:          m.name,
		activeLoanIDs: loans,
		isOverdue:     m.isOverdue,
		pendingEvents: events,
	}
}
