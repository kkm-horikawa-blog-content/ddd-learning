package memory

import (
	"sync"

	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

// EventBus は In-Process EventBus。Phase 4 で Outbox パターンに進化させる。
type EventBus struct {
	mu        sync.Mutex
	published []domain.DomainEvent
}

func NewEventBus() *EventBus { return &EventBus{} }

func (b *EventBus) Publish(e domain.DomainEvent) {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.published = append(b.published, e)
}

func (b *EventBus) PublishAll(events []domain.DomainEvent) {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.published = append(b.published, events...)
}

func (b *EventBus) Published() []domain.DomainEvent {
	b.mu.Lock()
	defer b.mu.Unlock()
	out := make([]domain.DomainEvent, len(b.published))
	copy(out, b.published)
	return out
}
