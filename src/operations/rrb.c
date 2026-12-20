/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rrb.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 10:40:48 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:08:01 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rrb(t_stack *stack_b)
{
	if (!stack_b || stack_b->size < 2)
		return ;
	ft_reverse_rotate(stack_b);
	if (stack_b->bench)
		stack_b->bench->rrb++;
	write(1, "rrb\n", 4);
}
