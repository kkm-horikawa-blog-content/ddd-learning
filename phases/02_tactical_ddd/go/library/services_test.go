package library

import (
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestOverdueFineCalculator(t *testing.T) {
	t.Run("default 100 yen", func(t *testing.T) {
		c := DefaultOverdueFineCalculator()
		assert.Equal(t, 100, c.FinePerDay().Yen())
	})

	t.Run("custom", func(t *testing.T) {
		c := NewOverdueFineCalculator(NewMoneyOrPanic(50))
		assert.Equal(t, 50, c.FinePerDay().Yen())
	})
}

func makePair(t *testing.T, isOverdue bool, loans int, bookBorrowed bool) MemberBookPair {
	t.Helper()
	m, err := NewMember(GenerateMemberID(), "Alice")
	require.NoError(t, err)
	if isOverdue {
		m.MarkOverdue(time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC))
	}
	for i := 0; i < loans; i++ {
		_, err := m.Borrow(
			GenerateBookID(),
			GenerateLoanID(),
			time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC),
			DefaultLoanPeriod(),
		)
		require.NoError(t, err)
	}

	b, err := NewBook(GenerateBookID(), "x")
	require.NoError(t, err)
	if bookBorrowed {
		require.NoError(t, b.LendTo(GenerateMemberID()))
	}
	return MemberBookPair{Member: m, Book: b}
}

func TestCanBorrowSpec(t *testing.T) {
	t.Run("ok when member ok and book available", func(t *testing.T) {
		spec := CanBorrowSpec{}
		assert.True(t, spec.IsSatisfiedBy(makePair(t, false, 0, false)))
	})

	t.Run("fails when member overdue", func(t *testing.T) {
		assert.False(t, CanBorrowSpec{}.IsSatisfiedBy(makePair(t, true, 0, false)))
	})

	t.Run("fails when book borrowed", func(t *testing.T) {
		assert.False(t, CanBorrowSpec{}.IsSatisfiedBy(makePair(t, false, 0, true)))
	})

	t.Run("fails when member at max", func(t *testing.T) {
		assert.False(t, CanBorrowSpec{}.IsSatisfiedBy(makePair(t, false, MaxActiveLoans, false)))
	})
}

// ジェネリック合成のテスト用ダミー spec
type alwaysTrue struct{}

func (alwaysTrue) IsSatisfiedBy(any) bool { return true }

type alwaysFalse struct{}

func (alwaysFalse) IsSatisfiedBy(any) bool { return false }

func TestSpecCombinators(t *testing.T) {
	T := alwaysTrue{}
	F := alwaysFalse{}

	t.Run("and", func(t *testing.T) {
		assert.True(t, AndSpec[any]{Left: T, Right: T}.IsSatisfiedBy(nil))
		assert.False(t, AndSpec[any]{Left: T, Right: F}.IsSatisfiedBy(nil))
	})

	t.Run("or", func(t *testing.T) {
		assert.True(t, OrSpec[any]{Left: F, Right: T}.IsSatisfiedBy(nil))
		assert.False(t, OrSpec[any]{Left: F, Right: F}.IsSatisfiedBy(nil))
	})

	t.Run("not", func(t *testing.T) {
		assert.False(t, NotSpec[any]{Inner: T}.IsSatisfiedBy(nil))
	})
}
