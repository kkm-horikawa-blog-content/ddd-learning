// Step 3.1 Use Case: 会員登録
package usecase

import (
	"context"

	"github.com/m-horikawa/ddd-learning/phase03/internal/application"
	"github.com/m-horikawa/ddd-learning/phase03/internal/domain"
)

type RegisterMember struct {
	members application.MemberRepository
	uow     application.UnitOfWork
	events  application.EventBus
}

func NewRegisterMember(
	m application.MemberRepository,
	u application.UnitOfWork,
	e application.EventBus,
) *RegisterMember {
	return &RegisterMember{members: m, uow: u, events: e}
}

func (uc *RegisterMember) Execute(
	ctx context.Context,
	cmd application.RegisterMemberCommand,
) (application.RegisterMemberResult, error) {
	var result application.RegisterMemberResult
	var pendingEvents []domain.DomainEvent

	err := uc.uow.Run(ctx, func(ctx context.Context) error {
		id := domain.GenerateMemberID()
		member, err := domain.NewMember(id, cmd.Name)
		if err != nil {
			return err
		}
		if err := uc.members.Save(ctx, member); err != nil {
			return err
		}
		pendingEvents = member.PullEvents()
		result = application.RegisterMemberResult{
			MemberID: member.ID().String(),
			Name:     member.Name(),
		}
		return nil
	})
	if err != nil {
		return application.RegisterMemberResult{}, err
	}

	uc.events.PublishAll(pendingEvents)
	return result, nil
}
