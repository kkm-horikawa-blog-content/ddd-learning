// Step 3.3 In-Memory UnitOfWork
//
// fn が error を返したらスナップショットから復元 (rollback)、
// nil なら scrap する (commit)。
package memory

import "context"

type UnitOfWork struct {
	members *MemberRepository
	books   *BookRepository
	loans   *LoanRepository
}

func NewUnitOfWork(m *MemberRepository, b *BookRepository, l *LoanRepository) *UnitOfWork {
	return &UnitOfWork{members: m, books: b, loans: l}
}

func (u *UnitOfWork) Run(
	ctx context.Context,
	fn func(ctx context.Context) error,
) (err error) {
	mSnap := u.members.Snapshot()
	bSnap := u.books.Snapshot()
	lSnap := u.loans.Snapshot()

	defer func() {
		if r := recover(); r != nil {
			u.members.Restore(mSnap)
			u.books.Restore(bSnap)
			u.loans.Restore(lSnap)
			panic(r) // panic は最終手段。再 panic で呼び出し元に伝える
		}
	}()

	if err = fn(ctx); err != nil {
		u.members.Restore(mSnap)
		u.books.Restore(bSnap)
		u.loans.Restore(lSnap)
	}
	return err
}
