// Step 3.2 In-Memory Repository 実装
package memory

import (
	"context"
	"fmt"
	"sync"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

// MemberRepository は In-Memory の MemberRepository 実装。
// 並行アクセスに備えて mutex を持つ (Go の慣用)。
type MemberRepository struct {
	mu    sync.RWMutex
	store map[domain.MemberID]*domain.Member
}

func NewMemberRepository() *MemberRepository {
	return &MemberRepository{store: map[domain.MemberID]*domain.Member{}}
}

func (r *MemberRepository) Get(_ context.Context, id domain.MemberID) (*domain.Member, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	m, ok := r.store[id]
	if !ok {
		return nil, fmt.Errorf("%w: %s", application.ErrMemberNotFound, id)
	}
	return m, nil
}

func (r *MemberRepository) Save(_ context.Context, m *domain.Member) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store[m.ID()] = m
	return nil
}

// Snapshot は UoW がロールバック用に使う。
func (r *MemberRepository) Snapshot() map[domain.MemberID]*domain.Member {
	r.mu.RLock()
	defer r.mu.RUnlock()
	out := make(map[domain.MemberID]*domain.Member, len(r.store))
	for k, v := range r.store {
		out[k] = v.Clone()
	}
	return out
}

func (r *MemberRepository) Restore(s map[domain.MemberID]*domain.Member) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store = s
}

// --- BookRepository ---

type BookRepository struct {
	mu    sync.RWMutex
	store map[domain.BookID]*domain.Book
}

func NewBookRepository() *BookRepository {
	return &BookRepository{store: map[domain.BookID]*domain.Book{}}
}

func (r *BookRepository) Get(_ context.Context, id domain.BookID) (*domain.Book, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	b, ok := r.store[id]
	if !ok {
		return nil, fmt.Errorf("%w: %s", application.ErrBookNotFound, id)
	}
	return b, nil
}

func (r *BookRepository) Save(_ context.Context, b *domain.Book) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store[b.ID()] = b
	return nil
}

func (r *BookRepository) Snapshot() map[domain.BookID]*domain.Book {
	r.mu.RLock()
	defer r.mu.RUnlock()
	out := make(map[domain.BookID]*domain.Book, len(r.store))
	for k, v := range r.store {
		out[k] = v.Clone()
	}
	return out
}

func (r *BookRepository) Restore(s map[domain.BookID]*domain.Book) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store = s
}

// --- LoanRepository ---

type LoanRepository struct {
	mu    sync.RWMutex
	store map[domain.LoanID]*domain.Loan
}

func NewLoanRepository() *LoanRepository {
	return &LoanRepository{store: map[domain.LoanID]*domain.Loan{}}
}

func (r *LoanRepository) Get(_ context.Context, id domain.LoanID) (*domain.Loan, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	l, ok := r.store[id]
	if !ok {
		return nil, fmt.Errorf("%w: %s", application.ErrLoanNotFound, id)
	}
	return l, nil
}

func (r *LoanRepository) Save(_ context.Context, l *domain.Loan) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store[l.ID()] = l
	return nil
}

func (r *LoanRepository) FindActiveByMemberAndBook(
	_ context.Context,
	memberID domain.MemberID,
	bookID domain.BookID,
) (*domain.Loan, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	for _, l := range r.store {
		if l.MemberID() == memberID && l.BookID() == bookID && !l.IsReturned() {
			return l, nil
		}
	}
	return nil, fmt.Errorf("%w: active loan for %s/%s", application.ErrLoanNotFound, memberID, bookID)
}

func (r *LoanRepository) Snapshot() map[domain.LoanID]*domain.Loan {
	r.mu.RLock()
	defer r.mu.RUnlock()
	out := make(map[domain.LoanID]*domain.Loan, len(r.store))
	for k, v := range r.store {
		out[k] = v.Clone()
	}
	return out
}

func (r *LoanRepository) Restore(s map[domain.LoanID]*domain.Loan) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.store = s
}
