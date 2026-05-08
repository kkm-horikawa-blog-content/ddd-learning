// Step 3.1 Use Case: 返却
package usecase

import (
	"context"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

type ReturnBook struct {
	members       application.MemberRepository
	books         application.BookRepository
	loans         application.LoanRepository
	uow           application.UnitOfWork
	clock         application.Clock
	events        application.EventBus
	fineCalculator *domain.OverdueFineCalculator
}

func NewReturnBook(
	m application.MemberRepository,
	b application.BookRepository,
	l application.LoanRepository,
	u application.UnitOfWork,
	c application.Clock,
	e application.EventBus,
	fc *domain.OverdueFineCalculator,
) *ReturnBook {
	return &ReturnBook{
		members: m, books: b, loans: l, uow: u, clock: c, events: e, fineCalculator: fc,
	}
}

func (uc *ReturnBook) Execute(
	ctx context.Context,
	cmd application.ReturnBookCommand,
) (application.ReturnBookResult, error) {
	memberID, err := domain.NewMemberID(cmd.MemberID)
	if err != nil {
		return application.ReturnBookResult{}, err
	}
	bookID, err := domain.NewBookID(cmd.BookID)
	if err != nil {
		return application.ReturnBookResult{}, err
	}
	today := uc.clock.Today()

	var result application.ReturnBookResult
	var pendingEvents []domain.DomainEvent

	txErr := uc.uow.Run(ctx, func(ctx context.Context) error {
		loan, err := uc.loans.FindActiveByMemberAndBook(ctx, memberID, bookID)
		if err != nil {
			return err
		}
		member, err := uc.members.Get(ctx, memberID)
		if err != nil {
			return err
		}
		book, err := uc.books.Get(ctx, bookID)
		if err != nil {
			return err
		}

		event, err := loan.ReturnAt(today, uc.fineCalculator.FinePerDay())
		if err != nil {
			return err
		}
		if err := book.ReturnFrom(memberID); err != nil {
			return err
		}
		member.RecordReturn(loan.ID())

		// 全 active loan を返却したなら overdue を解消
		if member.ActiveLoansCount() == 0 && member.IsOverdue() {
			member.ResolveOverdue(today)
		}

		if err := uc.loans.Save(ctx, loan); err != nil {
			return err
		}
		if err := uc.books.Save(ctx, book); err != nil {
			return err
		}
		if err := uc.members.Save(ctx, member); err != nil {
			return err
		}

		pendingEvents = append(pendingEvents, loan.PullEvents()...)
		pendingEvents = append(pendingEvents, member.PullEvents()...)
		result = application.ReturnBookResult{
			LoanID:     loan.ID().String(),
			ReturnedAt: event.ReturnedAt,
			FineYen:    event.Fine.Yen(),
		}
		return nil
	})
	if txErr != nil {
		return application.ReturnBookResult{}, txErr
	}

	uc.events.PublishAll(pendingEvents)
	return result, nil
}
