/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rrb.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 10:40:48 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 11:09:14 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rrb(t_stack *stack_b)
{
	if (!stack_b || stack_b->size < 2)
		return ;
	ft_reverse_rotate(stack_b);
	write(1, "rrb\n", 4);
}
