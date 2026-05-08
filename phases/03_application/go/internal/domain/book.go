// Step 2.1 / 2.4 / 2.5 Book Aggregate
//
// Book は Aggregate Root。
// 不変条件:
//   - 同時に 1 人しか借りられない (borrowedBy が IsZero または特定の MemberID)

package domain

import "fmt"

// Book は本 Aggregate Root。
type Book struct {
	id         BookID
	title      string
	borrowedBy MemberID // IsZero() なら貸出可能
}

// NewBook は新規書籍を構築する。
func NewBook(id BookID, title string) (*Book, error) {
	if id.IsZero() {
		return nil, fmt.Errorf("book id is required")
	}
	if title == "" {
		return nil, fmt.Errorf("book title cannot be empty")
	}
	return &Book{id: id, title: title}, nil
}

// ReconstructBook は永続化からの復元用。
func ReconstructBook(id BookID, title string, borrowedBy MemberID) *Book {
	return &Book{id: id, title: title, borrowedBy: borrowedBy}
}

// --- 読み取り ---

func (b *Book) ID() BookID         { return b.id }
func (b *Book) Title() string      { return b.title }
func (b *Book) IsAvailable() bool  { return b.borrowedBy.IsZero() }
func (b *Book) BorrowedBy() MemberID { return b.borrowedBy }

// --- 同一性 ---

func (b *Book) Equals(other *Book) bool {
	if other == nil {
		return false
	}
	return b.id == other.id
}

// --- 振る舞い ---

// LendTo は貸出状態にする。
func (b *Book) LendTo(memberID MemberID) error {
	if !b.borrowedBy.IsZero() {
		return fmt.Errorf("%w: book %s already borrowed by %s", ErrBookNotAvailable, b.id, b.borrowedBy)
	}
	b.borrowedBy = memberID
	return nil
}

// ReturnFrom は返却状態にする。借りていた本人かを検証する。
func (b *Book) ReturnFrom(memberID MemberID) error {
	if b.borrowedBy.IsZero() {
		return fmt.Errorf("%w: book %s is not borrowed", ErrCannotReturn, b.id)
	}
	if b.borrowedBy != memberID {
		return fmt.Errorf(
			"%w: book %s was borrowed by %s, not %s",
			ErrCannotReturn, b.id, b.borrowedBy, memberID,
		)
	}
	b.borrowedBy = MemberID{}
	return nil
}

// Clone は深いコピーを返す。Book は内部に slice/map を持たないので浅いコピーで足りる。
func (b *Book) Clone() *Book {
	cp := *b
	return &cp
}
