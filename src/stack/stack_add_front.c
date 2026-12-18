/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   stack_add_front.c                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:09:57 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 07:05:35 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	ft_stack_add_front(t_stack *stack, t_node *new_node)
{
	if (!stack || !new_node)
	{
		return ;
	}
	new_node->prev = NULL;
	new_node->next = stack->top;
	if (stack->top)
	{
		stack->top->prev = new_node;
	}
	stack->top = new_node;
	stack->size++;
}
