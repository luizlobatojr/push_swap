/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   medium_sort.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/18 07:52:31 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 08:11:06 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static void	push_chunks(t_stack *a, t_stack *b, int chunk)
{
	int	i;

	i = 0;
	while (a->size > 0)
	{
		if (a->top->index <= i)
		{
			pb(a, b);
			rb(b);
			i++;
		}
		else if (a->top->index <= i + chunk)
		{
			pb(a, b);
			i++;
		}
		else
			ra(a);
	}
}

static void	push_back(t_stack *a, t_stack *b)
{
	int	position;

	while (b->size > 0)
	{
		position = medium_find_max_position(b);
		medium_move_max_to_top(b, position);
		pa(a, b);
	}
}

void	medium_sort(t_stack *stack_a, t_stack *stack_b)
{
	int	chunk;

	if (!stack_a || !stack_b || stack_a->size < 2)
		return ;
	chunk = medium_get_chunk_size(stack_a->size);
	push_chunks(stack_a, stack_b, chunk);
	push_back(stack_a, stack_b);
}
