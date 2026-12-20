/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ss.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:54:13 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:12:06 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	ss(t_stack *stack_a, t_stack *stack_b)
{
	int	swapped_a;
	int	swapped_b;

	swapped_a = ft_swap_top(stack_a);
	swapped_b = ft_swap_top(stack_b);
	if (swapped_a || swapped_b)
	{
		if (stack_a && stack_a->bench)
			stack_a->bench->ss++;
		else if (stack_b && stack_b->bench)
			stack_b->bench->ss++;
		write(1, "ss\n", 3);
	}
}
