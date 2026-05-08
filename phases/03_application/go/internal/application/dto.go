// Step 3.5 DTO と Boundary
//
// Use Case の入出力。Entity を境界の外に漏らさない。

package application

import "time"

// --- Register Member ---

type RegisterMemberCommand struct {
	Name string
}

type RegisterMemberResult struct {
	MemberID string
	Name     string
}

// --- Register Book ---

type RegisterBookCommand struct {
	Title string
}

type RegisterBookResult struct {
	BookID string
	Title  string
}

// --- Borrow Book ---

type BorrowBookCommand struct {
	MemberID string
	BookID   string
}

type BorrowBookResult struct {
	LoanID     string
	MemberID   string
	BookID     string
	BorrowedAt time.Time
	DueAt      time.Time
}

// --- Return Book ---

type ReturnBookCommand struct {
	MemberID string
	BookID   string
}

type ReturnBookResult struct {
	LoanID     string
	ReturnedAt time.Time
	FineYen    int
}
