/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ra.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 07:40:02 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 20:06:00 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	ra(t_stack *stack_a)
{
	if (!stack_a || stack_a->size < 2)
		return ;
	ft_rotate(stack_a);
	if (stack_a->bench)
		stack_a->bench->ra++;
	write(1, "ra\n", 3);
}
