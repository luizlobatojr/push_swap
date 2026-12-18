/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   stack_add_back.c                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:59:35 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 07:34:40 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	ft_stack_add_back(t_stack *stack, t_node *new_node)
{
	t_node	*last;

	if (!stack || !new_node)
	{
		return ;
	}
	if (!stack->top)
	{
		new_node->prev = NULL;
		stack->top = new_node;
	}
	else
	{
		last = stack->top;
		while (last->next)
			last = last->next;
		last->next = new_node;
		new_node->prev = last;
	}
	stack->size++;
}
