// Package application は Use Case とそれが依存する Port の宣言を持つ。
// Application 層はここから Domain は import するが、Infrastructure は import してはいけない。
package application

import (
	"context"
	"errors"
	"time"

	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

// --- Step 3.2 Repository (Aggregate Root ごとに 1 つ) ---

var (
	ErrMemberNotFound = errors.New("member not found")
	ErrBookNotFound   = errors.New("book not found")
	ErrLoanNotFound   = errors.New("loan not found")
)

// MemberRepository は Member Aggregate の永続化を抽象化する Port。
// Use Case はこの interface にだけ依存し、In-Memory / SQL の違いを知らない。
type MemberRepository interface {
	Get(ctx context.Context, id domain.MemberID) (*domain.Member, error)
	Save(ctx context.Context, member *domain.Member) error
}

type BookRepository interface {
	Get(ctx context.Context, id domain.BookID) (*domain.Book, error)
	Save(ctx context.Context, book *domain.Book) error
}

type LoanRepository interface {
	Get(ctx context.Context, id domain.LoanID) (*domain.Loan, error)
	Save(ctx context.Context, loan *domain.Loan) error
	FindActiveByMemberAndBook(
		ctx context.Context,
		memberID domain.MemberID,
		bookID domain.BookID,
	) (*domain.Loan, error)
}

// --- Step 3.3 Unit of Work ---

// UnitOfWork は複数 Repository を 1 トランザクションで束ねる Port。
// Go の慣用句として「関数を渡す」形式 (Run with closure)。
// クロージャで起きた error は自動的に rollback、nil なら commit する。
type UnitOfWork interface {
	Run(ctx context.Context, fn func(ctx context.Context) error) error
}

// --- 副次的な Port ---

// Clock は現在日時の取得を抽象化する。テストで FixedClock に差し替えるため。
type Clock interface {
	Today() time.Time
}

// EventBus は Domain Event の配信先。
type EventBus interface {
	Publish(event domain.DomainEvent)
	PublishAll(events []domain.DomainEvent)
}
