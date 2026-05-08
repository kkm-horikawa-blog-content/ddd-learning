package library

import (
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestLoanWindow(t *testing.T) {
	t.Run("valid", func(t *testing.T) {
		w, err := NewLoanWindow(
			time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC),
			time.Date(2026, 5, 15, 0, 0, 0, 0, time.UTC),
		)
		require.NoError(t, err)
		assert.Equal(t, 0, w.DaysOverdue(time.Date(2026, 5, 10, 0, 0, 0, 0, time.UTC)))
		assert.Equal(t, 5, w.DaysOverdue(time.Date(2026, 5, 20, 0, 0, 0, 0, time.UTC)))
	})

	t.Run("due before borrowed rejected", func(t *testing.T) {
		_, err := NewLoanWindow(
			time.Date(2026, 5, 10, 0, 0, 0, 0, time.UTC),
			time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC),
		)
		assert.Error(t, err)
	})

	t.Run("is_overdue_at boundary", func(t *testing.T) {
		w, _ := NewLoanWindow(
			time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC),
			time.Date(2026, 5, 15, 0, 0, 0, 0, time.UTC),
		)
		assert.False(t, w.IsOverdueAt(time.Date(2026, 5, 14, 0, 0, 0, 0, time.UTC)))
		assert.False(t, w.IsOverdueAt(time.Date(2026, 5, 15, 0, 0, 0, 0, time.UTC))) // 同日は延滞ではない
		assert.True(t, w.IsOverdueAt(time.Date(2026, 5, 16, 0, 0, 0, 0, time.UTC)))
	})
}

func TestIssueLoan(t *testing.T) {
	today := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)

	t.Run("default period", func(t *testing.T) {
		loan, err := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		require.NoError(t, err)
		assert.Equal(t, today, loan.Window().BorrowedAt())
		assert.Equal(t, today.AddDate(0, 0, 14), loan.Window().DueAt())
		assert.False(t, loan.IsReturned())
	})

	t.Run("custom period", func(t *testing.T) {
		p, _ := NewLoanPeriod(7)
		loan, err := IssueLoan(GenerateMemberID(), GenerateBookID(), today, p)
		require.NoError(t, err)
		assert.Equal(t, today.AddDate(0, 0, 7), loan.Window().DueAt())
	})
}

func TestLoanReturn(t *testing.T) {
	today := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)
	finePerDay := NewMoneyOrPanic(100)

	t.Run("within period no fine", func(t *testing.T) {
		loan, _ := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		event, err := loan.ReturnAt(today.AddDate(0, 0, 9), finePerDay)
		require.NoError(t, err)
		assert.True(t, event.Fine.Equals(ZeroMoney()))
		assert.True(t, loan.IsReturned())
	})

	t.Run("overdue fine", func(t *testing.T) {
		loan, _ := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		// due = +14 = 5/15, return on 5/20 = 5 日延滞
		event, err := loan.ReturnAt(time.Date(2026, 5, 20, 0, 0, 0, 0, time.UTC), finePerDay)
		require.NoError(t, err)
		assert.Equal(t, 500, event.Fine.Yen())
	})

	t.Run("cannot return twice", func(t *testing.T) {
		loan, _ := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		_, _ = loan.ReturnAt(today.AddDate(0, 0, 9), finePerDay)
		_, err := loan.ReturnAt(today.AddDate(0, 0, 10), finePerDay)
		assert.True(t, errors.Is(err, ErrCannotReturn))
	})

	t.Run("cannot return before borrowed", func(t *testing.T) {
		loan, _ := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		_, err := loan.ReturnAt(today.AddDate(0, 0, -1), finePerDay)
		assert.True(t, errors.Is(err, ErrCannotReturn))
	})

	t.Run("pull events drains", func(t *testing.T) {
		loan, _ := IssueLoan(GenerateMemberID(), GenerateBookID(), today, DefaultLoanPeriod())
		_, _ = loan.ReturnAt(today.AddDate(0, 0, 9), finePerDay)
		assert.Len(t, loan.PullEvents(), 1)
		assert.Empty(t, loan.PullEvents())
	})
}
