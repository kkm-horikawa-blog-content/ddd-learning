// Step 2.6 Domain Event
//
// 過去形命名。一度作ったら変更しない（書き換えない慣習）。
// Go には immutable struct がないので、フィールドは公開のままだが「書き換えない」を
// 慣習で守る。一度生成したら新しい struct を作って差し替えるのが Go 流。

package library

import "time"

// BookBorrowed は貸出が発生したという事実。
type BookBorrowed struct {
	MemberID   MemberID
	BookID     BookID
	LoanID     LoanID
	BorrowedAt time.Time
	DueAt      time.Time
}

// BookReturned は返却が発生したという事実。
type BookReturned struct {
	MemberID   MemberID
	BookID     BookID
	LoanID     LoanID
	ReturnedAt time.Time
	Fine       Money
}

// MemberBecameOverdue は会員が延滞状態になったという事実。
type MemberBecameOverdue struct {
	MemberID   MemberID
	OccurredAt time.Time
}

// MemberOverdueResolved は会員の延滞状態が解消されたという事実。
type MemberOverdueResolved struct {
	MemberID   MemberID
	OccurredAt time.Time
}

// DomainEvent はマーカー interface。すべての Domain Event はこれを満たす。
// Go では isEvent() 等のマーカーメソッドで union を表現する慣用。
type DomainEvent interface {
	isDomainEvent()
}

func (BookBorrowed) isDomainEvent()          {}
func (BookReturned) isDomainEvent()          {}
func (MemberBecameOverdue) isDomainEvent()   {}
func (MemberOverdueResolved) isDomainEvent() {}
