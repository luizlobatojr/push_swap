/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   swap_top.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:49:54 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 11:10:35 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int	ft_swap_top(t_stack *stack)
{
	t_node	*first;
	t_node	*second;
	int		temp;

	if (!stack || stack->size < 2)
		return (0);
	first = stack->top;
	if (!first || !first->next)
		return (0);
	second = first->next;
	temp = first->value;
	first->value = second->value;
	second->value = temp;
	temp = first->index;
	first->index = second->index;
	second->index = temp;
	return (1);
}
