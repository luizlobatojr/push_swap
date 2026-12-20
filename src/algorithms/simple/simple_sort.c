/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   simple_sort.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/18 06:31:49 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 19:15:11 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static void	move_min_to_top(t_stack *stack, int position)
{
	int	steps;

	if (position <= stack->size / 2)
	{
		while (position > 0)
		{
			ra(stack);
			position--;
		}
	}
	else
	{
		steps = stack->size - position;
		while (steps > 0)
		{
			rra(stack);
			steps--;
		}
	}
}

static int	find_min_position(t_stack *stack)
{
	t_node	*current;
	int		min;
	int		position;
	int		min_position;

	current = stack->top;
	min = current->index;
	position = 0;
	min_position = 0;
	while (current)
	{
		if (current->index < min)
		{
			min = current->index;
			min_position = position;
		}
		current = current->next;
		position++;
	}
	return (min_position);
}

void	simple_sort(t_stack *stack_a, t_stack *stack_b)
{
	int	position;

	if (!stack_a || !stack_b || stack_a->size < 2)
		return ;
	while (stack_a->size > 0)
	{
		position = find_min_position(stack_a);
		move_min_to_top(stack_a, position);
		pb(stack_a, stack_b);
	}
	while (stack_b->size > 0)
		pa(stack_a, stack_b);
}
