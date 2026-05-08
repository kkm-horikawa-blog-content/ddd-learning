// Step 3.1 Use Case: 書籍登録
package usecase

import (
	"context"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

type RegisterBook struct {
	books  application.BookRepository
	uow    application.UnitOfWork
	events application.EventBus
}

func NewRegisterBook(
	b application.BookRepository,
	u application.UnitOfWork,
	e application.EventBus,
) *RegisterBook {
	return &RegisterBook{books: b, uow: u, events: e}
}

func (uc *RegisterBook) Execute(
	ctx context.Context,
	cmd application.RegisterBookCommand,
) (application.RegisterBookResult, error) {
	var result application.RegisterBookResult

	err := uc.uow.Run(ctx, func(ctx context.Context) error {
		id := domain.GenerateBookID()
		book, err := domain.NewBook(id, cmd.Title)
		if err != nil {
			return err
		}
		if err := uc.books.Save(ctx, book); err != nil {
			return err
		}
		result = application.RegisterBookResult{
			BookID: book.ID().String(),
			Title:  book.Title(),
		}
		return nil
	})
	if err != nil {
		return application.RegisterBookResult{}, err
	}
	return result, nil
}
