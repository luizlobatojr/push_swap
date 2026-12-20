/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rra.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 10:37:51 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:09:08 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rra(t_stack *stack_a)
{
	if (!stack_a || stack_a->size < 2)
		return ;
	ft_reverse_rotate(stack_a);
	if (stack_a->bench)
		stack_a->bench->rra++;
	write(1, "rra\n", 4);
}
