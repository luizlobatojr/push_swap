/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rb.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 07:40:27 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:08:15 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rb(t_stack *stack_b)
{
	if (!stack_b || stack_b->size < 2)
		return ;
	ft_rotate(stack_b);
	if (stack_b->bench)
		stack_b->bench->rb++;
	write(1, "rb\n", 3);
}
