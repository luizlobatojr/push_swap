/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rr.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 07:43:06 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:07:15 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rr(t_stack *stack_a, t_stack *stack_b)
{
	int	rotated_a;
	int	rotated_b;

	rotated_a = 0;
	rotated_b = 0;
	if (stack_a && stack_a->size >= 2)
		rotated_a = 1;
	if (stack_b && stack_b->size >= 2)
		rotated_b = 1;
	if (rotated_a)
		ft_rotate(stack_a);
	if (rotated_b)
		ft_rotate(stack_b);
	if (rotated_a || rotated_b)
	{
		if (stack_a && stack_a->bench)
			stack_a->bench->rr++;
		else if (stack_b && stack_b->bench)
			stack_b->bench->rr++;
		write(1, "rr\n", 3);
	}
}
