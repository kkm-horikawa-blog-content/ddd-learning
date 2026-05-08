// Phase 3 統合テスト: Use Case + Repository + UoW + EventBus が協調して動くかを検証する。
package internal_test

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	internal "github.com/m-horikawa/ddd-learning/phase03/internal"
	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/application/usecase"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
	"github.com/m-horikawa/ddd-learning/phase03/internal/infrastructure/memory"
)

func mustDate(year, month, day int) time.Time {
	return time.Date(year, time.Month(month), day, 0, 0, 0, 0, time.UTC)
}

func TestFullBorrowAndReturnCycle(t *testing.T) {
	ctx := context.Background()
	c := internal.BuildContainer(mustDate(2026, 5, 1))

	member, err := c.RegisterMember.Execute(ctx, application.RegisterMemberCommand{Name: "Alice"})
	require.NoError(t, err)

	book, err := c.RegisterBook.Execute(ctx, application.RegisterBookCommand{Title: "Clean Architecture"})
	require.NoError(t, err)

	borrow, err := c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: member.MemberID, BookID: book.BookID,
	})
	require.NoError(t, err)
	assert.Equal(t, mustDate(2026, 5, 1), borrow.BorrowedAt)
	assert.Equal(t, mustDate(2026, 5, 15), borrow.DueAt)

	// 期間内に返却 → 延滞料 0
	ret, err := c.ReturnBook.Execute(ctx, application.ReturnBookCommand{
		MemberID: member.MemberID, BookID: book.BookID,
	})
	require.NoError(t, err)
	assert.Equal(t, 0, ret.FineYen)
}

func TestOverdueReturnChargesFine(t *testing.T) {
	ctx := context.Background()

	// 借りる時点では 5/1
	c := internal.BuildContainer(mustDate(2026, 5, 1))
	m, err := c.RegisterMember.Execute(ctx, application.RegisterMemberCommand{Name: "Alice"})
	require.NoError(t, err)
	b, err := c.RegisterBook.Execute(ctx, application.RegisterBookCommand{Title: "DDD"})
	require.NoError(t, err)
	_, err = c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	require.NoError(t, err)

	// 5/25 で返却する別の ReturnBook UC を作る (10 日延滞)
	clock25 := memory.NewFixedClock(mustDate(2026, 5, 25))
	uow := memory.NewUnitOfWork(c.Members, c.Books, c.Loans)
	returnUC := usecase.NewReturnBook(
		c.Members, c.Books, c.Loans, uow, clock25, c.Events,
		domain.DefaultOverdueFineCalculator(),
	)

	ret, err := returnUC.Execute(ctx, application.ReturnBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	require.NoError(t, err)
	assert.Equal(t, 10*100, ret.FineYen)
}

func TestMaxLoansEnforcedAcrossUseCases(t *testing.T) {
	ctx := context.Background()
	c := internal.BuildContainer(mustDate(2026, 5, 1))

	m, err := c.RegisterMember.Execute(ctx, application.RegisterMemberCommand{Name: "Alice"})
	require.NoError(t, err)

	bookIDs := make([]string, 4)
	for i := range bookIDs {
		b, err := c.RegisterBook.Execute(ctx, application.RegisterBookCommand{Title: "x"})
		require.NoError(t, err)
		bookIDs[i] = b.BookID
	}

	for i := 0; i < 3; i++ {
		_, err := c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
			MemberID: m.MemberID, BookID: bookIDs[i],
		})
		require.NoError(t, err)
	}

	// 4 冊目は弾かれる (Aggregate の不変条件が UoW 越しに守られている)
	_, err = c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: m.MemberID, BookID: bookIDs[3],
	})
	assert.True(t, errors.Is(err, domain.ErrCannotBorrow))
}

func TestUoWRollbackOnFailureKeepsStateConsistent(t *testing.T) {
	ctx := context.Background()
	c := internal.BuildContainer(mustDate(2026, 5, 1))

	m, err := c.RegisterMember.Execute(ctx, application.RegisterMemberCommand{Name: "Alice"})
	require.NoError(t, err)
	b, err := c.RegisterBook.Execute(ctx, application.RegisterBookCommand{Title: "x"})
	require.NoError(t, err)

	// まず 1 回貸出を完了させて Member の active_loans を 1 にする
	_, err = c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	require.NoError(t, err)

	memberID, _ := domain.NewMemberID(m.MemberID)
	stored, err := c.Members.Get(ctx, memberID)
	require.NoError(t, err)
	require.Equal(t, 1, stored.ActiveLoansCount())

	// 同じ本を再度借りようとする → BookNotAvailable → UoW rollback
	_, err = c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	assert.True(t, errors.Is(err, domain.ErrBookNotAvailable))

	// active_loans は変わっていない
	after, err := c.Members.Get(ctx, memberID)
	require.NoError(t, err)
	assert.Equal(t, 1, after.ActiveLoansCount())
}

func TestEventsArePublished(t *testing.T) {
	ctx := context.Background()
	c := internal.BuildContainer(mustDate(2026, 5, 1))

	m, err := c.RegisterMember.Execute(ctx, application.RegisterMemberCommand{Name: "Alice"})
	require.NoError(t, err)
	b, err := c.RegisterBook.Execute(ctx, application.RegisterBookCommand{Title: "x"})
	require.NoError(t, err)

	_, err = c.BorrowBook.Execute(ctx, application.BorrowBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	require.NoError(t, err)
	_, err = c.ReturnBook.Execute(ctx, application.ReturnBookCommand{
		MemberID: m.MemberID, BookID: b.BookID,
	})
	require.NoError(t, err)

	hasBorrowed := false
	hasReturned := false
	for _, e := range c.Events.Published() {
		switch e.(type) {
		case domain.BookBorrowed:
			hasBorrowed = true
		case domain.BookReturned:
			hasReturned = true
		}
	}
	assert.True(t, hasBorrowed, "BookBorrowed should be published")
	assert.True(t, hasReturned, "BookReturned should be published")
}
