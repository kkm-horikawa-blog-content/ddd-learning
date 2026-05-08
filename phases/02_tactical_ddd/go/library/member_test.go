package library

import (
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func makeMember(t *testing.T, name string) *Member {
	t.Helper()
	if name == "" {
		name = "Alice"
	}
	m, err := NewMember(GenerateMemberID(), name)
	require.NoError(t, err)
	return m
}

func TestMemberIdentity(t *testing.T) {
	t.Run("equal by id only", func(t *testing.T) {
		mid := NewMemberIDOrPanic("m-001")
		a, _ := NewMember(mid, "Alice")
		b, _ := NewMember(mid, "Bob") // 名前違うが同じ ID
		assert.True(t, a.Equals(b))
	})
}

func TestMemberBorrow(t *testing.T) {
	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)

	t.Run("can borrow when no loans", func(t *testing.T) {
		m := makeMember(t, "")
		assert.True(t, m.CanBorrow())
	})

	t.Run("borrow records event and state", func(t *testing.T) {
		m := makeMember(t, "")
		bookID := GenerateBookID()
		loanID := GenerateLoanID()

		event, err := m.Borrow(bookID, loanID, today, DefaultLoanPeriod())
		require.NoError(t, err)

		assert.Equal(t, m.ID(), event.MemberID)
		assert.Equal(t, bookID, event.BookID)
		assert.Equal(t, loanID, event.LoanID)
		assert.Equal(t, today, event.BorrowedAt)
		assert.Equal(t, today.AddDate(0, 0, 14), event.DueAt)
		assert.Equal(t, 1, m.ActiveLoansCount())
	})

	t.Run("cannot borrow when overdue", func(t *testing.T) {
		m := makeMember(t, "")
		m.MarkOverdue(today)

		_, err := m.Borrow(GenerateBookID(), GenerateLoanID(), today, DefaultLoanPeriod())
		require.Error(t, err)
		assert.True(t, errors.Is(err, ErrCannotBorrow))
	})

	t.Run("cannot borrow at max loans", func(t *testing.T) {
		m := makeMember(t, "")
		for i := 0; i < MaxActiveLoans; i++ {
			_, err := m.Borrow(GenerateBookID(), GenerateLoanID(), today, DefaultLoanPeriod())
			require.NoError(t, err)
		}
		assert.False(t, m.CanBorrow())
		_, err := m.Borrow(GenerateBookID(), GenerateLoanID(), today, DefaultLoanPeriod())
		assert.True(t, errors.Is(err, ErrCannotBorrow))
	})

	t.Run("duplicate loan id rejected", func(t *testing.T) {
		m := makeMember(t, "")
		loanID := GenerateLoanID()
		_, err := m.Borrow(GenerateBookID(), loanID, today, DefaultLoanPeriod())
		require.NoError(t, err)
		_, err = m.Borrow(GenerateBookID(), loanID, today, DefaultLoanPeriod())
		assert.True(t, errors.Is(err, ErrCannotBorrow))
	})
}

func TestMemberReturn(t *testing.T) {
	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)

	t.Run("record return removes from active", func(t *testing.T) {
		m := makeMember(t, "")
		loanID := GenerateLoanID()
		_, _ = m.Borrow(GenerateBookID(), loanID, today, DefaultLoanPeriod())

		m.RecordReturn(loanID)
		assert.Equal(t, 0, m.ActiveLoansCount())
	})

	t.Run("record return idempotent", func(t *testing.T) {
		m := makeMember(t, "")
		m.RecordReturn(GenerateLoanID()) // 何もしない
		assert.Equal(t, 0, m.ActiveLoansCount())
	})
}

func TestMemberOverdue(t *testing.T) {
	today := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)

	t.Run("mark emits event once", func(t *testing.T) {
		m := makeMember(t, "")
		_, ok := m.MarkOverdue(today)
		assert.True(t, ok)
		assert.True(t, m.IsOverdue())
	})

	t.Run("mark idempotent", func(t *testing.T) {
		m := makeMember(t, "")
		m.MarkOverdue(today)
		_, ok := m.MarkOverdue(today)
		assert.False(t, ok)
	})

	t.Run("resolve emits event", func(t *testing.T) {
		m := makeMember(t, "")
		m.MarkOverdue(today)
		_, ok := m.ResolveOverdue(today.AddDate(0, 0, 10))
		assert.True(t, ok)
		assert.False(t, m.IsOverdue())
	})
}

func TestMemberPullEvents(t *testing.T) {
	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)
	m := makeMember(t, "")
	_, _ = m.Borrow(GenerateBookID(), GenerateLoanID(), today, DefaultLoanPeriod())
	m.MarkOverdue(today.AddDate(0, 0, 1))

	events := m.PullEvents()
	assert.Len(t, events, 2)
	assert.Empty(t, m.PullEvents()) // 2 回目は空
}
