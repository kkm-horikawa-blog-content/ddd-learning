// Package library は Phase 1 の「悪い実装」Go 版。
//
// ⚠️ これは悪い見本。Phase 2 以降で段階的にリファクタリングする出発点。
//
// 含まれる悪臭:
//   - God Function (BorrowBook / ReturnBook に責務を詰め込みすぎ)
//   - Primitive Obsession (string / int だらけ)
//   - Feature Envy (関数がデータを取り出して外で判断)
//   - Shotgun Surgery (ルールが定数とコードに散らばる)
//   - Anemic Domain Model (Member/Book は struct だが振る舞いを持たない)
package library

import (
	"errors"
	"fmt"
	"time"
)

// ---- 設定値 (悪臭: マジックナンバーの定数化はしたが Member の概念に紐付いていない) ----

const (
	MaxActiveLoans    = 3
	LoanPeriodDays    = 14
	OverdueFinePerDay = 100 // 円
)

// ---- "DB" 相当のパッケージ状態 (悪臭: グローバル状態) ----

type memberRow struct {
	ID          string
	Name        string
	LoansCount  int
	IsOverdue   bool
}

type bookRow struct {
	ID        string
	Title     string
	Available bool
}

// Loan は貸出記録。
// 悪臭: 振る舞いがなくただのデータ袋 (Anemic Domain Model)。
type Loan struct {
	MemberID   string
	BookID     string
	BorrowedAt time.Time
	DueAt      time.Time
	ReturnedAt *time.Time // nil = 未返却
}

var (
	members = map[string]*memberRow{}
	books   = map[string]*bookRow{}
	loans   = []*Loan{}
)

// ---- ドメインエラー (sentinel) ----

var (
	ErrMemberNotFound      = errors.New("member not found")
	ErrBookNotFound        = errors.New("book not found")
	ErrMemberAlreadyExists = errors.New("member already exists")
	ErrBookAlreadyExists   = errors.New("book already exists")
	ErrMemberOverdue       = errors.New("member is overdue, cannot borrow")
	ErrMaxLoansReached     = errors.New("member already has max loans")
	ErrBookNotAvailable    = errors.New("book not available")
	ErrLoanNotFound        = errors.New("active loan not found")
)

// ---- 操作 (God Function の塊) ----

func RegisterMember(id, name string) error {
	if _, ok := members[id]; ok {
		return fmt.Errorf("%w: %s", ErrMemberAlreadyExists, id)
	}
	members[id] = &memberRow{ID: id, Name: name}
	return nil
}

func RegisterBook(id, title string) error {
	if _, ok := books[id]; ok {
		return fmt.Errorf("%w: %s", ErrBookAlreadyExists, id)
	}
	books[id] = &bookRow{ID: id, Title: title, Available: true}
	return nil
}

// BorrowBook は 9 つのことをやっている (Python 版と同じく God Function)。
//
//  1. 会員存在確認
//  2. 会員延滞確認
//  3. 会員貸出上限確認
//  4. 本存在確認
//  5. 本可用性確認
//  6. 貸出期限計算
//  7. 本在庫更新
//  8. 会員貸出数更新
//  9. 貸出記録追加
func BorrowBook(memberID, bookID string, today time.Time) (*Loan, error) {
	// 1. 会員存在確認
	member, ok := members[memberID]
	if !ok {
		return nil, fmt.Errorf("%w: %s", ErrMemberNotFound, memberID)
	}

	// 2. 会員延滞確認 (Feature Envy: member の中身を見て外で判断)
	if member.IsOverdue {
		return nil, fmt.Errorf("%w: %s", ErrMemberOverdue, memberID)
	}

	// 3. 会員貸出上限確認 (Shotgun Surgery: MaxActiveLoans が member の外にある)
	if member.LoansCount >= MaxActiveLoans {
		return nil, fmt.Errorf("%w (%d): %s", ErrMaxLoansReached, MaxActiveLoans, memberID)
	}

	// 4. 本存在確認
	book, ok := books[bookID]
	if !ok {
		return nil, fmt.Errorf("%w: %s", ErrBookNotFound, bookID)
	}

	// 5. 本可用性確認
	if !book.Available {
		return nil, fmt.Errorf("%w: %s", ErrBookNotAvailable, bookID)
	}

	// 6. 貸出期限計算
	dueAt := today.AddDate(0, 0, LoanPeriodDays)

	// 7. 本在庫更新
	book.Available = false

	// 8. 会員貸出数更新
	member.LoansCount++

	// 9. 貸出記録追加
	loan := &Loan{
		MemberID:   memberID,
		BookID:     bookID,
		BorrowedAt: today,
		DueAt:      dueAt,
	}
	loans = append(loans, loan)
	return loan, nil
}

// ReturnBook は返却処理。延滞料金を返す。
// 悪臭: 同じく God Function、複数の責務が同居。
func ReturnBook(memberID, bookID string, today time.Time) (int, error) {
	// 該当 loan を線形探索 (悪臭)
	var target *Loan
	for _, l := range loans {
		if l.MemberID == memberID && l.BookID == bookID && l.ReturnedAt == nil {
			target = l
			break
		}
	}

	if target == nil {
		return 0, fmt.Errorf("%w: %s / %s", ErrLoanNotFound, memberID, bookID)
	}

	// 延滞料計算 (悪臭: 計算ロジックが他の責務と同じ関数に同居)
	fine := 0
	if today.After(target.DueAt) {
		daysOverdue := int(today.Sub(target.DueAt).Hours() / 24)
		fine = daysOverdue * OverdueFinePerDay
	}

	// 状態更新 (Feature Envy: 4 つのオブジェクトを外から書き換え)
	target.ReturnedAt = &today
	books[target.BookID].Available = true
	members[memberID].LoansCount--

	// 延滞中フラグ更新 (悪臭: ルールが暗黙的)
	overdue := false
	for _, l := range loans {
		if l.MemberID == memberID && l.ReturnedAt == nil && today.After(l.DueAt) {
			overdue = true
			break
		}
	}
	members[memberID].IsOverdue = overdue

	return fine, nil
}

// ResetAll はテスト間でグローバル状態をリセットするためのヘルパー。
// 悪臭: グローバル状態のせいでこんな関数が必要になる。
func ResetAll() {
	members = map[string]*memberRow{}
	books = map[string]*bookRow{}
	loans = []*Loan{}
}
