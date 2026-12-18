/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   rra.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 10:37:51 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 11:11:18 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

void	rra(t_stack *stack_a)
{
	if (!stack_a || stack_a->size < 2)
		return ;
	ft_reverse_rotate(stack_a);
	write(1, "rra\n", 4);
}
