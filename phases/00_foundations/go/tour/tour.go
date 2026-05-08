// Package tour は Phase 0 の文法ツアー Go 側コード。
// notes.md の Step 0.4 と並べて読むこと。python/tour.py に対応する。
package tour

import (
	"errors"
	"fmt"
)

// --- 0.4.2 struct (Python の dataclass に対応) ---

// Member は会員を表す。
// 大文字始まりのフィールド/型は package 外部に公開される（Go の強制ルール）。
// これが「型レベルのカプセル化」で、DDD の Aggregate Root の入口制限と相性がよい。
type Member struct {
	ID   string
	Name string
	Age  int
}

// --- 0.4.3 メソッドとレシーバ ---

// Greet は値レシーバ（m はコピー）。読むだけのメソッドはこちらが安全。
func (m Member) Greet() string {
	return "Hello, " + m.Name
}

// Rename はポインタレシーバ（*m）。状態を変更するメソッドはこちらが必要。
// Python と違い、レシーバの種類を明示的に選ぶ。
func (m *Member) Rename(newName string) {
	m.Name = newName
}

// --- 0.4.4 interface (Python の Protocol に対応) ---

// MemberRepository は「使う側」が定義する慣用句に従う。
// Infrastructure 層は implement 宣言をせず、シグネチャの一致だけで自動的に満たす。
type MemberRepository interface {
	FindByID(id string) (Member, error)
}

// InMemoryMemberRepository は MemberRepository を満たす具体実装。
// Go では「implements MemberRepository」と書く必要がない（structural typing）。
type InMemoryMemberRepository struct {
	store map[string]Member
}

// NewInMemoryMemberRepository は構築用のコンストラクタ関数。
// Go には class init がないので、こうした New<Type> 関数で組み立てるのが慣用句。
func NewInMemoryMemberRepository() *InMemoryMemberRepository {
	return &InMemoryMemberRepository{store: map[string]Member{}}
}

func (r *InMemoryMemberRepository) Save(m Member) {
	r.store[m.ID] = m
}

func (r *InMemoryMemberRepository) FindByID(id string) (Member, error) {
	m, ok := r.store[id]
	if !ok {
		return Member{}, fmt.Errorf("find member %s: %w", id, ErrMemberNotFound)
	}
	return m, nil
}

// --- 0.4.5 error (Python の例外と対比) ---

// ErrMemberNotFound はドメインエラー。
// Python の `class MemberNotFoundError(Exception)` に対応する Go の慣用句。
// 値として比較できるよう、package 変数で sentinel を定義する。
var ErrMemberNotFound = errors.New("member not found")

// FindMember は repo を抽象（interface）として受け取り、
// 具体的な実装（InMemory / SQL / etc.）を知らない。
// これが Dependency Inversion の最小例。
func FindMember(repo MemberRepository, id string) (Member, error) {
	return repo.FindByID(id)
}

// --- 0.4.7 スライス (Python のリストに対応) ---

// DoubleAll は内包表記の Go 版。append + for ループで書くのが基本。
func DoubleAll(xs []int) []int {
	out := make([]int, 0, len(xs))
	for _, x := range xs {
		out = append(out, x*2)
	}
	return out
}

// --- 0.4.8 ジェネリクス (Go 1.18+) ---

// FirstOr は Python の first_or に対応。
// 型パラメータ [T any] が type レベルの抽象。
func FirstOr[T any](xs []T, defaultVal T) T {
	if len(xs) == 0 {
		return defaultVal
	}
	return xs[0]
}
