/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ss.c                                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:54:13 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 05:58:19 by lubatist         ###   ########.fr       */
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
		write(1, "ss\n", 3);
}
