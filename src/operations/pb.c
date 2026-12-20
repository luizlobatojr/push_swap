/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   pb.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 06:17:29 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:05:39 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	pb(t_stack *stack_a, t_stack *stack_b)
{
	if (!stack_a || stack_a->size == 0)
		return ;
	ft_push(stack_a, stack_b);
	if (stack_a && stack_a->bench)
		stack_a->bench->pb++;
	write(1, "pb\n", 3);
}
