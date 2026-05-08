package tour

import (
	"errors"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestStructBasic(t *testing.T) {
	m := Member{ID: "m1", Name: "Alice", Age: 30}
	assert.Equal(t, "Hello, Alice", m.Greet())
}

func TestMutationViaPointerReceiver(t *testing.T) {
	m := Member{ID: "m1", Name: "Alice", Age: 30}
	m.Rename("Bob")
	// Rename はポインタレシーバなので、m の Name は書き換わる
	assert.Equal(t, "Bob", m.Name)
}

func TestValueReceiverDoesNotMutate(t *testing.T) {
	// 比較学習用: もし Rename が値レシーバだったら m は変わらない、という挙動の確認
	// （Greet は値レシーバなので m を変えない、これは自明）
	m := Member{ID: "m1", Name: "Alice"}
	_ = m.Greet()
	assert.Equal(t, "Alice", m.Name)
}

func TestInterfaceStructuralTyping(t *testing.T) {
	repo := NewInMemoryMemberRepository()
	repo.Save(Member{ID: "m1", Name: "Alice", Age: 30})

	// FindMember は MemberRepository interface を要求するが、
	// *InMemoryMemberRepository は implement 宣言なしで満たす
	m, err := FindMember(repo, "m1")
	require.NoError(t, err)
	assert.Equal(t, "Alice", m.Name)
}

func TestDomainSentinelError(t *testing.T) {
	repo := NewInMemoryMemberRepository()
	_, err := FindMember(repo, "missing")
	require.Error(t, err)

	// errors.Is で sentinel エラーを判定
	// Python の `except MemberNotFoundError:` に相当
	assert.True(t, errors.Is(err, ErrMemberNotFound))
}

func TestDoubleAll(t *testing.T) {
	assert.Equal(t, []int{2, 4, 6}, DoubleAll([]int{1, 2, 3}))
}

func TestFirstOrGeneric(t *testing.T) {
	assert.Equal(t, 10, FirstOr([]int{10, 20}, 0))
	assert.Equal(t, 99, FirstOr([]int{}, 99))
	// 型推論で string にも使える
	assert.Equal(t, "hello", FirstOr([]string{"hello"}, ""))
}
