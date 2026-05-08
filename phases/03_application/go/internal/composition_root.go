// Step 3.6 Composition Root
//
// 依存解決の単一の場所。Use Case を作るためのコードはここだけ。
package internal

import (
	"time"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/application/usecase"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
	"github.com/m-horikawa/ddd-learning/phase03/internal/infrastructure/memory"
)

// Container は全 Use Case と依存を保持する。DI ライブラリ不要。
type Container struct {
	RegisterMember *usecase.RegisterMember
	RegisterBook   *usecase.RegisterBook
	BorrowBook     *usecase.BorrowBook
	ReturnBook     *usecase.ReturnBook

	// テスト・観察用に infra も公開
	Members *memory.MemberRepository
	Books   *memory.BookRepository
	Loans   *memory.LoanRepository
	Events  *memory.EventBus
}

// BuildContainer は In-Memory 実装で全 Use Case を組み立てる。
// today がゼロ値でなければ FixedClock、それ以外は SystemClock を使う。
func BuildContainer(today time.Time) *Container {
	members := memory.NewMemberRepository()
	books := memory.NewBookRepository()
	loans := memory.NewLoanRepository()
	uow := memory.NewUnitOfWork(members, books, loans)

	var clock application.Clock
	if today.IsZero() {
		clock = memory.NewSystemClock()
	} else {
		clock = memory.NewFixedClock(today)
	}
	events := memory.NewEventBus()
	fineCalc := domain.DefaultOverdueFineCalculator()

	return &Container{
		RegisterMember: usecase.NewRegisterMember(members, uow, events),
		RegisterBook:   usecase.NewRegisterBook(books, uow, events),
		BorrowBook:     usecase.NewBorrowBook(members, books, loans, uow, clock, events),
		ReturnBook:     usecase.NewReturnBook(members, books, loans, uow, clock, events, fineCalc),
		Members:        members,
		Books:          books,
		Loans:          loans,
		Events:         events,
	}
}
