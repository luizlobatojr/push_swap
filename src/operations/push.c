/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   push.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 06:06:51 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 12:06:13 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	ft_push(t_stack *src, t_stack *dst)
{
	t_node	*node;

	if (!src || !dst || src->size == 0)
	{
		return ;
	}
	node = src->top;
	src->top = node->next;
	if (src->top)
	{
		src->top->prev = NULL;
	}
	src->size--;
	node->prev = NULL;
	node->next = NULL;
	ft_stack_add_front(dst, node);
}
