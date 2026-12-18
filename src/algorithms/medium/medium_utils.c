/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   medium_utils.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/18 08:00:17 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 08:10:19 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int	medium_get_chunk_size(int size)
{
	int	chunk;

	chunk = 1;
	while (chunk * chunk < size)
		chunk++;
	return (chunk);
}

void	medium_move_max_to_top(t_stack *stack, int position)
{
	int	steps;

	if (position <= stack->size / 2)
	{
		while (position-- > 0)
			rb(stack);
	}
	else
	{
		steps = stack->size - position;
		while (steps-- > 0)
			rrb(stack);
	}
}

int	medium_find_max_position(t_stack *stack)
{
	t_node	*current;
	int		max;
	int		position;
	int		max_position;

	current = stack->top;
	max = current->index;
	position = 0;
	max_position = 0;
	while (current)
	{
		if (current->index > max)
		{
			max = current->index;
			max_position = position;
		}
		current = current->next;
		position++;
	}
	return (max_position);
}
