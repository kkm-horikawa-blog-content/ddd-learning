package library

import (
	"errors"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func makeBook(t *testing.T, title string) *Book {
	t.Helper()
	if title == "" {
		title = "Clean Architecture"
	}
	b, err := NewBook(GenerateBookID(), title)
	require.NoError(t, err)
	return b
}

func TestNewBookIsAvailable(t *testing.T) {
	b := makeBook(t, "")
	assert.True(t, b.IsAvailable())
	assert.True(t, b.BorrowedBy().IsZero())
}

func TestLendToMakesUnavailable(t *testing.T) {
	b := makeBook(t, "")
	memberID := GenerateMemberID()
	require.NoError(t, b.LendTo(memberID))

	assert.False(t, b.IsAvailable())
	assert.Equal(t, memberID, b.BorrowedBy())
}

func TestCannotLendWhenAlreadyBorrowed(t *testing.T) {
	b := makeBook(t, "")
	require.NoError(t, b.LendTo(GenerateMemberID()))

	err := b.LendTo(GenerateMemberID())
	assert.True(t, errors.Is(err, ErrBookNotAvailable))
}

func TestReturnMakesAvailable(t *testing.T) {
	b := makeBook(t, "")
	memberID := GenerateMemberID()
	require.NoError(t, b.LendTo(memberID))

	require.NoError(t, b.ReturnFrom(memberID))
	assert.True(t, b.IsAvailable())
}

func TestCannotReturnWhenNotBorrowed(t *testing.T) {
	b := makeBook(t, "")
	err := b.ReturnFrom(GenerateMemberID())
	assert.True(t, errors.Is(err, ErrCannotReturn))
}

func TestCannotReturnByDifferentMember(t *testing.T) {
	b := makeBook(t, "")
	borrower := GenerateMemberID()
	intruder := GenerateMemberID()
	require.NoError(t, b.LendTo(borrower))

	err := b.ReturnFrom(intruder)
	assert.True(t, errors.Is(err, ErrCannotReturn))
}
