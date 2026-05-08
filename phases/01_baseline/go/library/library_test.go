package library

import (
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// 各テスト前にグローバル状態をリセット。
// 悪臭: グローバル状態を採用したのでテストもこの形になる。
func setup(t *testing.T) {
	t.Helper()
	ResetAll()
}

func TestBorrowBookHappyPath(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	require.NoError(t, RegisterBook("b1", "Clean Architecture"))

	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)
	loan, err := BorrowBook("m1", "b1", today)
	require.NoError(t, err)

	assert.Equal(t, "m1", loan.MemberID)
	assert.Equal(t, "b1", loan.BookID)
	assert.Equal(t, today, loan.BorrowedAt)
	assert.Equal(t, today.AddDate(0, 0, LoanPeriodDays), loan.DueAt)
}

func TestCannotBorrowUnavailableBook(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	require.NoError(t, RegisterMember("m2", "Bob"))
	require.NoError(t, RegisterBook("b1", "Clean Architecture"))

	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)
	_, err := BorrowBook("m1", "b1", today)
	require.NoError(t, err)

	_, err = BorrowBook("m2", "b1", today)
	assert.True(t, errors.Is(err, ErrBookNotAvailable))
}

func TestCannotBorrowOverLimit(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	for i := 0; i < 4; i++ {
		require.NoError(t, RegisterBook("b"+string(rune('0'+i)), "book"))
	}

	today := time.Date(2026, 5, 8, 0, 0, 0, 0, time.UTC)
	_, err := BorrowBook("m1", "b0", today)
	require.NoError(t, err)
	_, err = BorrowBook("m1", "b1", today)
	require.NoError(t, err)
	_, err = BorrowBook("m1", "b2", today)
	require.NoError(t, err)

	_, err = BorrowBook("m1", "b3", today)
	assert.True(t, errors.Is(err, ErrMaxLoansReached))
}

func TestReturnNoFine(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	require.NoError(t, RegisterBook("b1", "DDD"))

	borrowDay := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)
	_, err := BorrowBook("m1", "b1", borrowDay)
	require.NoError(t, err)

	returnDay := time.Date(2026, 5, 10, 0, 0, 0, 0, time.UTC)
	fine, err := ReturnBook("m1", "b1", returnDay)
	require.NoError(t, err)
	assert.Equal(t, 0, fine)
}

func TestReturnWithOverdueFine(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	require.NoError(t, RegisterBook("b1", "DDD"))

	borrowDay := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)
	_, err := BorrowBook("m1", "b1", borrowDay)
	require.NoError(t, err)

	// due_at = 5/15, return on 5/20 = 5 日延滞
	returnDay := time.Date(2026, 5, 20, 0, 0, 0, 0, time.UTC)
	fine, err := ReturnBook("m1", "b1", returnDay)
	require.NoError(t, err)
	assert.Equal(t, 5*OverdueFinePerDay, fine)
}

func TestOverdueMemberCannotBorrowUntilReturned(t *testing.T) {
	setup(t)
	require.NoError(t, RegisterMember("m1", "Alice"))
	require.NoError(t, RegisterBook("b1", "DDD"))
	require.NoError(t, RegisterBook("b2", "Refactoring"))

	borrowDay := time.Date(2026, 5, 1, 0, 0, 0, 0, time.UTC)
	_, err := BorrowBook("m1", "b1", borrowDay)
	require.NoError(t, err)

	// 返却して延滞料を支払い、is_overdue が解消されることを確認
	returnDay := time.Date(2026, 5, 20, 0, 0, 0, 0, time.UTC)
	fine, err := ReturnBook("m1", "b1", returnDay)
	require.NoError(t, err)
	assert.Greater(t, fine, 0)

	// 別の本を借りられる
	_, err = BorrowBook("m1", "b2", returnDay)
	assert.NoError(t, err)
}
