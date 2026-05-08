// Step 3.1 Use Case: 貸出 — Phase 3 の主役。
//
// Phase 1 の BorrowBook 関数 (God Function) と見比べてほしい。
// ここではビジネスルールを判定していない。判定は Member.Borrow / Book.LendTo に委譲。
package usecase

import (
	"context"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

type BorrowBook struct {
	members application.MemberRepository
	books   application.BookRepository
	loans   application.LoanRepository
	uow     application.UnitOfWork
	clock   application.Clock
	events  application.EventBus
}

func NewBorrowBook(
	m application.MemberRepository,
	b application.BookRepository,
	l application.LoanRepository,
	u application.UnitOfWork,
	c application.Clock,
	e application.EventBus,
) *BorrowBook {
	return &BorrowBook{members: m, books: b, loans: l, uow: u, clock: c, events: e}
}

func (uc *BorrowBook) Execute(
	ctx context.Context,
	cmd application.BorrowBookCommand,
) (application.BorrowBookResult, error) {
	memberID, err := domain.NewMemberID(cmd.MemberID)
	if err != nil {
		return application.BorrowBookResult{}, err
	}
	bookID, err := domain.NewBookID(cmd.BookID)
	if err != nil {
		return application.BorrowBookResult{}, err
	}
	today := uc.clock.Today()

	var result application.BorrowBookResult
	var pendingEvents []domain.DomainEvent

	txErr := uc.uow.Run(ctx, func(ctx context.Context) error {
		// 1. Aggregate ロード
		member, err := uc.members.Get(ctx, memberID)
		if err != nil {
			return err
		}
		book, err := uc.books.Get(ctx, bookID)
		if err != nil {
			return err
		}

		// 2. Loan を Factory で発行
		loan, err := domain.IssueLoan(member.ID(), book.ID(), today, domain.DefaultLoanPeriod())
		if err != nil {
			return err
		}

		// 3. 各 Aggregate の状態遷移 (不変条件は Aggregate 内で守られる)
		if _, err := member.Borrow(book.ID(), loan.ID(), today, domain.DefaultLoanPeriod()); err != nil {
			return err
		}
		if err := book.LendTo(member.ID()); err != nil {
			return err
		}

		// 4. 永続化
		if err := uc.members.Save(ctx, member); err != nil {
			return err
		}
		if err := uc.books.Save(ctx, book); err != nil {
			return err
		}
		if err := uc.loans.Save(ctx, loan); err != nil {
			return err
		}

		// 5. result とイベント収集
		pendingEvents = append(pendingEvents, member.PullEvents()...)
		pendingEvents = append(pendingEvents, loan.PullEvents()...)
		result = application.BorrowBookResult{
			LoanID:     loan.ID().String(),
			MemberID:   member.ID().String(),
			BookID:     book.ID().String(),
			BorrowedAt: loan.Window().BorrowedAt(),
			DueAt:      loan.Window().DueAt(),
		}
		return nil
	})
	if txErr != nil {
		return application.BorrowBookResult{}, txErr
	}

	// 6. commit 後にイベント発行
	uc.events.PublishAll(pendingEvents)
	return result, nil
}
